"""Tests for the precipitation amounts."""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from custom_components.weatherstation.logic.precipitation import PrecipitationTracker

pytestmark = pytest.mark.unit

# A Wednesday.
NOON = datetime(2026, 12, 16, 12, tzinfo=ZoneInfo("Europe/Berlin"))
DRY_AFTER = 15 * 60


@pytest.fixture
def precipitation() -> PrecipitationTracker:
    """Return a tracker that has seen its first reading."""
    tracker = PrecipitationTracker(DRY_AFTER)
    tracker.read(NOON, 100)
    return tracker


def test_first_reading_is_only_the_baseline(precipitation: PrecipitationTracker) -> None:
    """What the gauge collected before is not today's precipitation."""
    assert (precipitation.today, precipitation.this_week, precipitation.rate()) == (0, 0, 0)
    assert not precipitation.is_active(NOON)


def test_precipitation_ends_after_the_counter_stood_still(precipitation: PrecipitationTracker) -> None:
    """The precipitation is over exactly when the configured time has passed without a rise."""
    precipitation.read(NOON, 100.3)

    assert precipitation.is_active(NOON + timedelta(minutes=14, seconds=59))
    assert not precipitation.is_active(NOON + timedelta(minutes=15))


def test_rate_covers_the_last_hour(precipitation: PrecipitationTracker) -> None:
    """An increment leaves the rate after sixty minutes but stays in the totals."""
    precipitation.read(NOON, 102)
    precipitation.read(NOON + timedelta(minutes=30), 103)
    assert precipitation.rate() == 3

    precipitation.advance(NOON + timedelta(minutes=60))
    assert precipitation.rate() == 1
    assert precipitation.today == 3


def test_day_and_week_start_at_local_midnight(precipitation: PrecipitationTracker) -> None:
    """Today restarts every midnight, the week only on Monday."""
    precipitation.read(NOON, 104)

    precipitation.advance(NOON.replace(hour=23, minute=59))
    assert (precipitation.today, precipitation.this_week) == (4, 4)
    precipitation.advance(NOON.replace(day=17, hour=0))
    assert (precipitation.today, precipitation.this_week) == (0, 4)
    precipitation.advance(NOON.replace(day=20, hour=23, minute=59))
    assert precipitation.this_week == 4
    precipitation.advance(NOON.replace(day=21, hour=0))
    assert precipitation.this_week == 0


def test_counter_restart_is_not_precipitation(precipitation: PrecipitationTracker) -> None:
    """After a restart the counter goes on from its new level."""
    precipitation.read(NOON, 0)
    assert precipitation.today == 0
    assert not precipitation.is_active(NOON)

    precipitation.read(NOON, 0.5)
    assert precipitation.today == 0.5
    assert precipitation.is_active(NOON)


def test_short_drop_to_zero_does_not_count_everything_again(precipitation: PrecipitationTracker) -> None:
    """A gauge that briefly reports zero does not turn its whole total into precipitation."""
    precipitation.read(NOON, 0)
    precipitation.read(NOON, 0)
    precipitation.read(NOON, 100)
    assert precipitation.today == 0
    assert not precipitation.is_active(NOON)

    precipitation.read(NOON, 101)
    assert precipitation.today == 1


@pytest.mark.parametrize(("minutes", "rate"), [(30, 5), (90, 0)])
def test_precipitation_during_an_interruption(precipitation: PrecipitationTracker, minutes: int, rate: float) -> None:
    """It counts for the totals and, if it surely fell within the hour, the rate, but not as active now."""
    precipitation.interrupt()
    later = NOON + timedelta(minutes=minutes)
    precipitation.read(later, 105)

    assert (precipitation.today, precipitation.this_week) == (5, 5)
    assert precipitation.rate() == rate
    assert not precipitation.is_active(later)


def test_restored_state_counts_as_interruption(precipitation: PrecipitationTracker) -> None:
    """Precipitation that fell while Home Assistant was off is added on top of the stored totals."""
    precipitation.read(NOON, 101)
    restored = PrecipitationTracker(DRY_AFTER)
    restored.load(precipitation.dump())
    later = NOON + timedelta(hours=2)
    restored.read(later, 104)

    assert restored.today == 4
    assert not restored.is_active(later)
