"""Tests for the config, reconfigure and options flows."""

from unittest.mock import patch

import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.weatherstation import async_setup_entry
from custom_components.weatherstation.const import CONF_DRY_AFTER_MINUTES, CONF_PRESSURE_CHANGE_HOURS, DOMAIN
from custom_components.weatherstation.logic import Source
from homeassistant.config_entries import SOURCE_USER
from homeassistant.const import ATTR_UNIT_OF_MEASUREMENT, CONF_NAME, STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import entity_registry as er

SOURCES = {source.value: f"sensor.source_{source}" for source in Source}

SETUP_ENTRY = "custom_components.weatherstation.async_setup_entry"


@pytest.mark.usefixtures("source_states")
async def test_user_flow_creates_a_station(hass: HomeAssistant) -> None:
    """Sources end up in data, tunable values with their defaults in options."""
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"

    result = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_NAME: "Garden", **SOURCES})
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "units"

    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"temperature_unit": "°F"})
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Garden"
    assert result["data"] == SOURCES
    assert result["options"] == {
        CONF_PRESSURE_CHANGE_HOURS: 3,
        CONF_DRY_AFTER_MINUTES: 15,
        "temperature_unit": "°F",
        "pressure_unit": "hPa",
        "precipitation_unit": "mm",
        "wind_speed_unit": "km/h",
    }


@pytest.mark.parametrize(
    ("state", "unit", "selected", "errors"),
    [
        pytest.param("20", "°C", {}, {"base": "no_sources"}, id="nothing selected"),
        pytest.param("warm", "°C", {"temperature": "sensor.x"}, {"temperature": "not_numeric"}, id="text"),
        pytest.param("20", "km", {"temperature": "sensor.x"}, {"temperature": "unsupported_unit"}, id="wrong unit"),
    ],
)
async def test_user_flow_recovers_from_errors(
    hass: HomeAssistant,
    state: str,
    unit: str,
    selected: dict[str, str],
    errors: dict[str, str],
) -> None:
    """Each mistake is reported where it happened and can be corrected."""
    hass.states.async_set("sensor.x", state, {ATTR_UNIT_OF_MEASUREMENT: unit})
    hass.states.async_set("sensor.good", STATE_UNAVAILABLE)
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})

    result = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_NAME: "Garden", **selected})
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == errors

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_NAME: "Garden", "humidity": "sensor.good"}
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY


@pytest.mark.usefixtures("init_integration")
async def test_same_sensors_are_refused(hass: HomeAssistant) -> None:
    """A second station from exactly the same sensors would only duplicate the first."""
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_NAME: "Copy", **SOURCES})

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_reconfigure_removes_entities_without_source(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    init_integration: MockConfigEntry,
) -> None:
    """Entities whose sensor was deselected disappear, and the entry is set up again once."""
    assert entity_registry.async_get("binary_sensor.garden_rain") is not None

    with patch(SETUP_ENTRY, wraps=async_setup_entry) as setup_entry:
        result = await init_integration.start_reconfigure_flow(hass)
        assert result["type"] is FlowResultType.FORM
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {"temperature": SOURCES["temperature"]}
        )
        assert result["step_id"] == "units"
        result = await hass.config_entries.flow.async_configure(result["flow_id"], {"temperature_unit": "K"})
        await hass.async_block_till_done()

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    assert init_integration.data == {"temperature": SOURCES["temperature"]}
    assert init_integration.options == {"temperature_unit": "K"}
    assert setup_entry.call_count == 1
    assert {
        entry.entity_id for entry in er.async_entries_for_config_entry(entity_registry, init_integration.entry_id)
    } == {
        "sensor.garden_temperature",
        "sensor.garden_maximum_temperature_24_h",
        "sensor.garden_minimum_temperature_24_h",
    }


async def test_options_change_reloads_once(hass: HomeAssistant, init_integration: MockConfigEntry) -> None:
    """New options take effect through one reload."""
    with patch(SETUP_ENTRY, wraps=async_setup_entry) as setup_entry:
        result = await hass.config_entries.options.async_init(init_integration.entry_id)
        result = await hass.config_entries.options.async_configure(
            result["flow_id"], {CONF_PRESSURE_CHANGE_HOURS: 6, CONF_DRY_AFTER_MINUTES: 30}
        )
        await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert init_integration.options[CONF_PRESSURE_CHANGE_HOURS] == 6
    assert init_integration.options[CONF_DRY_AFTER_MINUTES] == 30
    assert setup_entry.call_count == 1


async def test_changed_units_reach_existing_entities(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    init_integration: MockConfigEntry,
) -> None:
    """Values are converted to newly selected units, except where the user set one on the entity itself."""
    entity_registry.async_update_entity_options(
        "sensor.garden_apparent_temperature", "sensor", {"unit_of_measurement": "K"}
    )
    result = await hass.config_entries.options.async_init(init_integration.entry_id)
    await hass.config_entries.options.async_configure(
        result["flow_id"],
        {"temperature_unit": "°F", "pressure_unit": "inHg", "precipitation_unit": "in", "wind_speed_unit": "m/s"},
    )
    await hass.async_block_till_done()

    shown = {
        key: (float(state.state), state.attributes[ATTR_UNIT_OF_MEASUREMENT])
        for key in (
            "temperature",
            "maximum_temperature_24_h",
            "apparent_temperature",
            "atmospheric_pressure",
            "total_precipitation",
            "precipitation_rate",
            "wind_speed",
        )
        if (state := hass.states.get(f"sensor.garden_{key}")) is not None
    }
    assert shown == {
        "temperature": (68, "°F"),
        "maximum_temperature_24_h": (68, "°F"),
        "apparent_temperature": (pytest.approx(291.55, abs=0.05), "K"),
        "atmospheric_pressure": (pytest.approx(29.91, abs=0.01), "inHg"),
        "total_precipitation": (pytest.approx(3.937, abs=0.001), "in"),
        "precipitation_rate": (0, "in/h"),
        "wind_speed": (2, "m/s"),
    }


@pytest.mark.parametrize(
    ("units", "precisions"),
    [
        ({"pressure_unit": "hPa", "precipitation_unit": "mm"}, (1, 1, 1, 1)),
        ({"pressure_unit": "inHg", "precipitation_unit": "in"}, (2, 2, 2, 2)),
        ({"pressure_unit": "bar", "precipitation_unit": "cm"}, (4, 4, 2, 1)),
    ],
)
async def test_large_units_show_enough_digits(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    init_integration: MockConfigEntry,
    units: dict[str, str],
    precisions: tuple[int, ...],
) -> None:
    """A millimeter or a hectopascal stays visible in a larger unit, also when the unit is changed later."""
    result = await hass.config_entries.options.async_init(init_integration.entry_id)
    await hass.config_entries.options.async_configure(
        result["flow_id"], {"temperature_unit": "°C", "wind_speed_unit": "m/s", **units}
    )
    await hass.async_block_till_done()

    shown = []
    for key in ("atmospheric_pressure", "air_pressure_change", "precipitation_today", "precipitation_rate"):
        entry = entity_registry.async_get(f"sensor.garden_{key}")
        assert entry is not None
        shown.append(entry.options["sensor"]["suggested_display_precision"])
    assert tuple(shown) == precisions
