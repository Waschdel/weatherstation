"""Tests for setup, storage and the entities a station offers."""

from datetime import timedelta
from typing import Any

from freezegun.api import FrozenDateTimeFactory
import pytest
from pytest_homeassistant.common import MockConfigEntry, async_fire_time_changed
from pytest_homeassistant.components.diagnostics import get_diagnostics_for_config_entry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.weatherstation.const import CONF_DRY_AFTER_MINUTES, CONF_PRESSURE_CHANGE_HOURS, DOMAIN
from custom_components.weatherstation.logic import Source
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import (
    ATTR_UNIT_OF_MEASUREMENT,
    EVENT_HOMEASSISTANT_FINAL_WRITE,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.setup import async_setup_component

SOURCES = {source.value: f"sensor.source_{source}" for source in Source}

pytestmark = pytest.mark.integration


async def _set(hass: HomeAssistant, source: str, value: str, unit: str | None) -> None:
    hass.states.async_set(SOURCES[source], value, {ATTR_UNIT_OF_MEASUREMENT: unit})
    await hass.async_block_till_done()


async def _wait(hass: HomeAssistant, freezer: FrozenDateTimeFactory, minutes: int) -> None:
    for _ in range(minutes):
        freezer.tick(timedelta(minutes=1))
        async_fire_time_changed(hass)
        await hass.async_block_till_done()


def _state(hass: HomeAssistant, entity_id: str) -> str:
    state = hass.states.get(entity_id)
    assert state is not None, entity_id
    return state.state


@pytest.mark.usefixtures("init_integration")
async def test_every_entity_with_all_sources(hass: HomeAssistant) -> None:
    """All sources give every measured and computed entity, in the source's own unit."""
    states = {
        state.entity_id: (state.state, state.attributes.get(ATTR_UNIT_OF_MEASUREMENT))
        for state in hass.states.async_all()
        if state.entity_id not in SOURCES.values()
    }

    assert states == {
        "binary_sensor.garden_rain": ("off", None),
        "sensor.garden_air_pressure_change": (STATE_UNKNOWN, "hPa"),
        "sensor.garden_apparent_temperature": ("18.4", "°C"),
        "sensor.garden_atmospheric_pressure": ("1013.0", "hPa"),
        "sensor.garden_humidity": ("50.0", "%"),
        "sensor.garden_maximum_temperature_24_h": ("20.0", "°C"),
        "sensor.garden_minimum_temperature_24_h": ("20.0", "°C"),
        "sensor.garden_precipitation_rate": ("0", "mm/h"),
        "sensor.garden_precipitation_this_week": ("0.0", "mm"),
        "sensor.garden_precipitation_today": ("0.0", "mm"),
        "sensor.garden_temperature": ("20.0", "°C"),
        "sensor.garden_total_precipitation": ("100.0", "mm"),
        "sensor.garden_wind_compass_point": ("ne", None),
        "sensor.garden_wind_direction": ("45.0", "°"),
        "sensor.garden_wind_speed": ("7.2", "km/h"),
    }


@pytest.mark.parametrize("missing", ["temperature", "humidity", "wind_speed"])
@pytest.mark.usefixtures("source_states")
async def test_apparent_temperature_needs_all_its_sources(hass: HomeAssistant, missing: str) -> None:
    """Without one of its three sources the sensor is not created; pressure is not one of them."""
    data = {source: entity_id for source, entity_id in SOURCES.items() if source not in {missing, "pressure"}}
    entry = MockConfigEntry(domain=DOMAIN, title="Garden", data=data)
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    assert entry.state is ConfigEntryState.LOADED
    assert hass.states.get("sensor.garden_apparent_temperature") is None


@pytest.mark.usefixtures("source_states")
async def test_apparent_temperature_does_not_need_pressure(hass: HomeAssistant) -> None:
    """Temperature, humidity and wind speed are enough."""
    data = {source: SOURCES[source] for source in ("temperature", "humidity", "wind_speed")}
    entry = MockConfigEntry(domain=DOMAIN, title="Garden", data=data)
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    assert _state(hass, "sensor.garden_apparent_temperature") == "18.4"


@pytest.mark.usefixtures("init_integration")
async def test_other_units_are_converted(hass: HomeAssistant) -> None:
    """The formula gets °C and m/s whatever the sources report."""
    await _set(hass, "temperature", "68", "°F")
    await _set(hass, "wind_speed", "2", "m/s")

    assert _state(hass, "sensor.garden_apparent_temperature") == "18.4"


@pytest.mark.usefixtures("init_integration")
async def test_precipitation_turns_on_and_off(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    """Precipitation starts with the first rise and ends after 15 minutes without another."""
    await _set(hass, "precipitation", "100.5", "mm")
    assert _state(hass, "binary_sensor.garden_rain") == "on"
    assert _state(hass, "sensor.garden_precipitation_rate") == "0.5"

    await _wait(hass, freezer, 14)
    assert _state(hass, "binary_sensor.garden_rain") == "on"
    await _wait(hass, freezer, 2)
    assert _state(hass, "binary_sensor.garden_rain") == "off"
    assert _state(hass, "sensor.garden_precipitation_rate") == "0.5"

    await _wait(hass, freezer, 45)
    assert float(_state(hass, "sensor.garden_precipitation_rate")) == 0


@pytest.mark.parametrize("config_entry", [{CONF_PRESSURE_CHANGE_HOURS: 1, CONF_DRY_AFTER_MINUTES: 15}], indirect=True)
@pytest.mark.usefixtures("init_integration")
async def test_pressure_change_over_the_configured_period(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    """The change is unknown until the history reaches back far enough."""
    await _wait(hass, freezer, 30)
    assert _state(hass, "sensor.garden_air_pressure_change") == STATE_UNKNOWN

    await _wait(hass, freezer, 31)
    await _set(hass, "pressure", "1010.5", "hPa")
    assert _state(hass, "sensor.garden_air_pressure_change") == "-2.5"


@pytest.mark.usefixtures("init_integration")
async def test_unavailable_source(hass: HomeAssistant) -> None:
    """Current values become unknown; what was already collected stays."""
    await _set(hass, "temperature", "25", "°C")
    await _set(hass, "precipitation", "101", "mm")
    hass.states.async_set(SOURCES["temperature"], STATE_UNAVAILABLE)
    hass.states.async_set(SOURCES["precipitation"], STATE_UNAVAILABLE)
    await hass.async_block_till_done()

    assert _state(hass, "sensor.garden_temperature") == STATE_UNKNOWN
    assert _state(hass, "sensor.garden_apparent_temperature") == STATE_UNKNOWN
    assert _state(hass, "binary_sensor.garden_rain") == STATE_UNKNOWN
    assert _state(hass, "sensor.garden_maximum_temperature_24_h") == "25.0"
    assert float(_state(hass, "sensor.garden_precipitation_today")) == 1


async def test_histories_survive_a_reload(hass: HomeAssistant, init_integration: MockConfigEntry) -> None:
    """Extremes and precipitation amounts continue, and precipitation missed in between is added."""
    await _set(hass, "temperature", "5", "°C")
    await _set(hass, "temperature", "12", "°C")
    await _set(hass, "precipitation", "102", "mm")
    await hass.config_entries.async_unload(init_integration.entry_id)
    assert init_integration.state is ConfigEntryState.NOT_LOADED
    await _set(hass, "precipitation", "103", "mm")
    await hass.config_entries.async_setup(init_integration.entry_id)
    await hass.async_block_till_done()

    assert _state(hass, "sensor.garden_minimum_temperature_24_h") == "5.0"
    assert _state(hass, "sensor.garden_maximum_temperature_24_h") == "20.0"
    assert float(_state(hass, "sensor.garden_precipitation_today")) == 3


async def test_histories_are_written_regularly_and_removed_with_the_entry(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    init_integration: MockConfigEntry,
    hass_storage: dict[str, Any],
) -> None:
    """A crash loses minutes, not the day, and a deleted station leaves nothing behind."""
    key = f"{DOMAIN}.{init_integration.entry_id}"
    await _set(hass, "precipitation", "102", "mm")
    assert key not in hass_storage

    await _wait(hass, freezer, 20)
    assert hass_storage[key]["data"]["histories"]["precipitation"]["today"] == 2

    await hass.config_entries.async_remove(init_integration.entry_id)
    await hass.async_block_till_done()
    assert key not in hass_storage


async def test_changes_right_before_a_shutdown_are_written(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    hass_storage: dict[str, Any],
) -> None:
    """Stopping within the first minute after setup does not lose what was collected."""
    await _set(hass, "precipitation", "102", "mm")

    hass.bus.async_fire(EVENT_HOMEASSISTANT_FINAL_WRITE)
    await hass.async_block_till_done()

    assert hass_storage[f"{DOMAIN}.{init_integration.entry_id}"]["data"]["histories"]["precipitation"]["today"] == 2


async def test_another_precipitation_gauge_starts_over(hass: HomeAssistant, init_integration: MockConfigEntry) -> None:
    """The difference between two gauges' totals is not precipitation."""
    hass.states.async_set("sensor.new_gauge", "900", {ATTR_UNIT_OF_MEASUREMENT: "mm"})
    hass.config_entries.async_update_entry(init_integration, data={**SOURCES, "precipitation": "sensor.new_gauge"})
    await hass.config_entries.async_reload(init_integration.entry_id)
    await hass.async_block_till_done()

    assert float(_state(hass, "sensor.garden_precipitation_today")) == 0


async def test_renamed_source_is_followed(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    config_entry: MockConfigEntry,
) -> None:
    """Changing a source sensor's entity ID neither breaks the station nor clears its history."""
    source = entity_registry.async_get_or_create("sensor", "test", "1", suggested_object_id="source_temperature")
    hass.states.async_set(source.entity_id, "3", {ATTR_UNIT_OF_MEASUREMENT: "°C"})
    config_entry.add_to_hass(hass)
    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()

    hass.states.async_set("sensor.roof", "10", {ATTR_UNIT_OF_MEASUREMENT: "°C"})
    hass.states.async_remove("sensor.roof")
    entity_registry.async_update_entity(source.entity_id, new_entity_id="sensor.roof")
    await hass.async_block_till_done()
    hass.states.async_set("sensor.roof", "10", {ATTR_UNIT_OF_MEASUREMENT: "°C"})
    await hass.async_block_till_done()

    assert config_entry.data["temperature"] == "sensor.roof"
    assert _state(hass, "sensor.garden_temperature") == "10.0"
    assert _state(hass, "sensor.garden_minimum_temperature_24_h") == "3.0"


# Home Assistant's own http component triggers this aiohttp warning.
@pytest.mark.filterwarnings("ignore::aiohttp.web_exceptions.NotAppKeyWarning")
async def test_device_and_diagnostics(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    device_registry: dr.DeviceRegistry,
    init_integration: MockConfigEntry,
) -> None:
    """One device belongs to the entry, and diagnostics show sources and values."""
    device = device_registry.async_get_device_by_identifier(
        (DOMAIN, init_integration.entry_id), init_integration.entry_id
    )
    assert device is not None
    assert device.name == "Garden"
    assert device.entry_type is None

    assert await async_setup_component(hass, "diagnostics", {})
    diagnostics = await get_diagnostics_for_config_entry(hass, hass_client, init_integration)
    assert diagnostics["entry"]["data"] == SOURCES
    assert diagnostics["coordinator"]["data"]["apparent_temperature"] == 18.4
