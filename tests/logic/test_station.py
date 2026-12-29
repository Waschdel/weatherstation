"""Tests for replaying past readings."""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from custom_components.weatherstation.logic import Source, WeatherStation

pytestmark = pytest.mark.unit

# A Wednesday.
NOON = datetime(2026, 12, 16, 12, tzinfo=ZoneInfo("Europe/Berlin"))


@pytest.fixture
def station() -> WeatherStation:
    """Return a station without any reading."""
    return WeatherStation(pressure_hours=3, dry_after=timedelta(minutes=15))


def test_replayed_temperature_holds_until_the_next_reading(station: WeatherStation) -> None:
    """A value reported before the window still counts while it held inside it."""
    station.replay(
        Source.TEMPERATURE,
        [(NOON - timedelta(hours=30), 2), (NOON - timedelta(hours=20), 9), (NOON - timedelta(hours=1), 6)],
        NOON,
    )

    data = station.snapshot(NOON, {})
    assert (data.temperature_min, data.temperature_max) == (2, 9)
    later = station.snapshot(NOON + timedelta(hours=5), {})
    assert (later.temperature_min, later.temperature_max) == (6, 9)


def test_replayed_pressure_gives_the_change(station: WeatherStation) -> None:
    """A pressure that did not change for hours is no hole in the history."""
    station.replay(Source.PRESSURE, [(NOON - timedelta(hours=8), 1020), (NOON - timedelta(hours=1), 1015)], NOON)

    assert station.snapshot(NOON, {}).pressure_change == -5


def test_replayed_precipitation_fills_day_week_and_rate(station: WeatherStation) -> None:
    """Increments land on the day they fell, and a drop to a missing value is no precipitation."""
    station.replay(
        Source.PRECIPITATION,
        [
            (NOON - timedelta(days=2, hours=12), 100),
            (NOON - timedelta(days=1), 103),
            (NOON - timedelta(hours=5), 104),
            (NOON - timedelta(hours=4), None),
            (NOON - timedelta(hours=3), 104),
            (NOON - timedelta(minutes=10), 104.5),
        ],
        NOON,
    )

    data = station.snapshot(NOON, {})
    assert data.precipitation_week == 4.5
    assert data.precipitation_today == 1.5
    assert data.precipitation_rate == 0.5
    assert data.precipitation_active is True
