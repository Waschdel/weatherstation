"""Tests for taking over the history Home Assistant already recorded."""

from datetime import datetime, timedelta
from unittest.mock import patch

from freezegun.api import FrozenDateTimeFactory
import pytest
from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.components.recorder.common import async_wait_recording_done
from sqlalchemy.exc import OperationalError

from custom_components.weatherstation.const import DOMAIN
from custom_components.weatherstation.coordinator.recorded import history_start
from custom_components.weatherstation.logic import Source
from homeassistant.components.recorder import Recorder
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import ATTR_UNIT_OF_MEASUREMENT, STATE_UNKNOWN
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

pytestmark = pytest.mark.integration

DATA = {"temperature": "sensor.t", "pressure": "sensor.p", "precipitation": "sensor.r"}


@pytest.fixture
async def recorded(recorder_mock: Recorder, hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    """Record five hours of a Wednesday, then stop at noon UTC."""
    await hass.config.async_set_time_zone("UTC")
    for hour, temperature, pressure, precipitation in ((7, 50, 1020, 10), (9, 41, 1016, 12), (11, 59, 1015, 13)):
        freezer.move_to(f"2026-12-16T{hour:02}:30:00+00:00")
        hass.states.async_set("sensor.t", str(temperature), {ATTR_UNIT_OF_MEASUREMENT: "°F"})
        hass.states.async_set("sensor.p", str(pressure), {ATTR_UNIT_OF_MEASUREMENT: "hPa"})
        hass.states.async_set("sensor.r", str(precipitation), {ATTR_UNIT_OF_MEASUREMENT: "mm"})
        await async_wait_recording_done(hass)
    freezer.tick(timedelta(minutes=30))


async def _set_up(hass: HomeAssistant, data: dict[str, str]) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, title="Garden", data=data)
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED
    return entry


def _value(hass: HomeAssistant, key: str) -> str:
    state = hass.states.get(f"sensor.garden_{key}")
    assert state is not None
    return state.state


@pytest.mark.usefixtures("recorded")
async def test_setup_takes_over_the_recorded_history(hass: HomeAssistant) -> None:
    """Right after setup the values cover the time before it, converted from the recorded units."""
    await _set_up(hass, DATA)

    assert float(_value(hass, "minimum_temperature_24_h")) == 41
    assert float(_value(hass, "maximum_temperature_24_h")) == 59
    assert float(_value(hass, "air_pressure_change")) == -5
    assert float(_value(hass, "precipitation_today")) == 3
    assert float(_value(hass, "precipitation_this_week")) == 3
    assert float(_value(hass, "precipitation_rate")) == 1


@pytest.mark.usefixtures("recorded")
async def test_recorded_history_is_read_only_once(hass: HomeAssistant) -> None:
    """A reload uses the stored history, so no precipitation is counted twice; a new source is read."""
    entry = await _set_up(hass, {key: DATA[key] for key in ("temperature", "precipitation")})
    with patch(
        "custom_components.weatherstation.coordinator.base.async_recorded_readings", return_value=[]
    ) as recorded_readings:
        await hass.config_entries.async_reload(entry.entry_id)
        await hass.async_block_till_done()
    recorded_readings.assert_not_called()
    assert float(_value(hass, "precipitation_today")) == 3

    hass.config_entries.async_update_entry(entry, data=DATA)
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert float(_value(hass, "air_pressure_change")) == -5
    assert float(_value(hass, "precipitation_today")) == 3


@pytest.mark.usefixtures("recorded")
async def test_database_error_does_not_prevent_setup(hass: HomeAssistant) -> None:
    """Without a readable history the station starts from the current values."""
    with patch(
        "custom_components.weatherstation.coordinator.recorded.history.state_changes_during_period",
        side_effect=OperationalError("select", {}, Exception("locked")),
    ):
        await _set_up(hass, DATA)

    assert _value(hass, "air_pressure_change") == STATE_UNKNOWN
    assert float(_value(hass, "minimum_temperature_24_h")) == 59


async def test_yesterday_is_read_on_a_monday(
    recorder_mock: Recorder, hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """On a Monday, yesterday lies before the week and partly more than 24 hours ago."""
    await hass.config.async_set_time_zone("UTC")
    for time, precipitation in (("19T22", 8), ("20T02", 10), ("20T20", 13), ("21T10", 14)):
        freezer.move_to(f"2026-12-{time}:00:00+00:00")
        hass.states.async_set("sensor.r", str(precipitation), {ATTR_UNIT_OF_MEASUREMENT: "mm"})
        await async_wait_recording_done(hass)
    freezer.tick(timedelta(hours=2))
    await _set_up(hass, {"precipitation": DATA["precipitation"]})

    assert float(_value(hass, "precipitation_yesterday")) == 5
    assert float(_value(hass, "precipitation_today")) == 1
    assert float(_value(hass, "precipitation_this_week")) == 1


@pytest.mark.parametrize("day", ["2026-03-29", "2026-10-25", "2026-12-16"])
async def test_a_day_of_history_is_24_hours_long(hass: HomeAssistant, day: str) -> None:
    """A clock change makes the day on the calendar shorter or longer, but not the window."""
    await hass.config.async_set_time_zone("Europe/Berlin")
    now = dt_util.as_local(datetime.fromisoformat(f"{day}T04:30:00+00:00"))
    start = history_start(Source.TEMPERATURE, now)

    assert start is not None
    assert now.timestamp() - start.timestamp() == timedelta(hours=24).total_seconds()


@pytest.mark.usefixtures("recorded")
async def test_unreadable_history_is_read_at_a_later_setup(hass: HomeAssistant) -> None:
    """Until then nothing collected is lost, and afterwards it is not read again."""
    unreadable = patch(
        "custom_components.weatherstation.coordinator.recorded.async_migration_in_progress", return_value=True
    )
    with unreadable:
        entry = await _set_up(hass, DATA)
        hass.states.async_set("sensor.r", "15", {ATTR_UNIT_OF_MEASUREMENT: "mm"})
        await hass.async_block_till_done()
        await hass.config_entries.async_reload(entry.entry_id)
        await hass.async_block_till_done()
    assert float(_value(hass, "precipitation_today")) == 2

    await async_wait_recording_done(hass)
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert float(_value(hass, "precipitation_today")) == 5
    assert float(_value(hass, "minimum_temperature_24_h")) == 41

    with patch("custom_components.weatherstation.coordinator.base.async_recorded_readings") as recorded_readings:
        await hass.config_entries.async_reload(entry.entry_id)
        await hass.async_block_till_done()
    recorded_readings.assert_not_called()
    assert float(_value(hass, "precipitation_today")) == 5
