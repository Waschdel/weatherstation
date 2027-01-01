"""Tests for replaying past readings."""

from datetime import UTC, datetime, timedelta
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
    assert data.precipitation_yesterday == 3
    assert data.precipitation_rate == 0.5
    assert data.precipitation_active is True


def test_apparent_temperature_uses_the_mean_wind(station: WeatherStation) -> None:
    """A gust shows partly and fades without a new reading; the wind speed itself stays the current one."""
    station.update(Source.TEMPERATURE, 0, NOON)
    station.update(Source.HUMIDITY, 80, NOON)
    station.update(Source.WIND_SPEED, 10 / 3.6, NOON)
    start = NOON + timedelta(minutes=10)
    station.update(Source.WIND_SPEED, 30 / 3.6, start)
    assert station.snapshot(start, {}).apparent_temperature == -3.3

    end = start + timedelta(minutes=1)
    station.advance(end)
    during = station.snapshot(end, {})
    assert during.apparent_temperature == -5.2
    assert during.wind_speed == 30 / 3.6

    station.update(Source.WIND_SPEED, 10 / 3.6, end)
    later = end + timedelta(minutes=2)
    station.advance(later)
    assert station.snapshot(later, {}).apparent_temperature == -3.3


def test_apparent_temperature_needs_a_current_wind_reading(station: WeatherStation) -> None:
    """The mean does not outlive the sensor, and starts over when it returns."""
    station.update(Source.TEMPERATURE, 0, NOON)
    station.update(Source.HUMIDITY, 80, NOON)
    station.update(Source.WIND_SPEED, 30 / 3.6, NOON)
    minute = timedelta(minutes=1)
    station.update(Source.WIND_SPEED, None, NOON + minute)
    assert station.snapshot(NOON + minute, {}).apparent_temperature is None

    station.update(Source.WIND_SPEED, 10 / 3.6, NOON + minute)
    assert station.snapshot(NOON + minute, {}).apparent_temperature == -3.3


@pytest.mark.parametrize("day", [datetime(2026, 10, 25), datetime(2026, 3, 29)])
def test_replay_leaves_no_hole_when_the_clocks_change(station: WeatherStation, day: datetime) -> None:
    """A constant pressure is known for every time of the last day, also around the clock change."""
    end = day.replace(hour=5, minute=30, tzinfo=ZoneInfo("Europe/Berlin"))
    station.replay(Source.PRESSURE, [(end - timedelta(days=1), 1000)], end)

    for minutes in range(0, 180, 10):
        now = (end.astimezone(UTC) + timedelta(minutes=minutes)).astimezone(end.tzinfo)
        station.advance(now)
        assert station.snapshot(now, {}).pressure_change == 0
