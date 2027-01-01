"""Tests for the rolling histories."""

import pytest

from custom_components.weatherstation.logic.history import RollingExtremes, RollingMean, SampledHistory

pytestmark = pytest.mark.unit


def test_extremes_leave_the_window() -> None:
    """An old extreme gives way to the next one that is still inside the window."""
    extremes = RollingExtremes(window=100)
    for time, value in ((0, 30), (10, 5), (50, 20), (60, 10)):
        extremes.add(time, value)

    assert extremes.extremes(60) == (5, 30)
    assert extremes.extremes(105) == (5, 20)
    assert extremes.extremes(120) == (10, 20)
    assert extremes.extremes(200) is None


def test_extremes_survive_storage() -> None:
    """A restored window gives the same answer."""
    extremes = RollingExtremes(window=100)
    extremes.add(0, 3)
    extremes.add(1, 8)
    restored = RollingExtremes(window=100)
    restored.load(extremes.dump())

    assert restored.extremes(2) == (3, 8)


def test_value_at_interpolates_and_respects_gaps() -> None:
    """Values are only made up between samples that are close enough."""
    history = SampledHistory(retention=1000, spacing=10, max_gap=100)
    history.add(100, 1000)
    history.add(105, 5000)
    history.add(120, 1010)
    history.add(400, 1020)

    assert history.value_at(99) is None
    assert history.value_at(110) == 1005
    assert history.value_at(120) == 1010
    assert history.value_at(200) is None
    assert history.value_at(450) == 1020
    assert history.value_at(600) is None


def test_history_drops_what_nobody_can_ask_for() -> None:
    """One sample beyond the retention stays, so its edge can still be read."""
    history = SampledHistory(retention=100, spacing=10, max_gap=100)
    for time in range(0, 300, 50):
        history.add(time, time)

    assert history.dump()[0][0] == 150
    assert history.value_at(150) == 150


def test_mean_weighs_values_by_how_long_they_held() -> None:
    """A short gust counts for as long as it lasted and leaves the window again."""
    mean = RollingMean(window=120)
    assert mean.mean(0) is None
    mean.add(0, 10)
    assert mean.mean(0) == 10
    mean.add(600, 30)
    assert mean.mean(600) == 10
    mean.add(660, 10)

    assert mean.mean(660) == 20
    assert mean.mean(720) == 20
    assert mean.mean(750) == 15
    assert mean.mean(780) == 10


def test_mean_starts_over_after_a_time_without_values() -> None:
    """What was measured before the gap no longer counts."""
    mean = RollingMean(window=120)
    mean.add(0, 30)
    mean.clear()
    mean.add(60, 10)

    assert mean.mean(90) == 10
