"""Tests for the stateless weather formulas."""

from itertools import pairwise

import pytest

from custom_components.weatherstation.logic.formulas import (
    apparent_temperature,
    compass_point,
    steadman_temperature,
    wind_chill,
)


@pytest.mark.unit
@pytest.mark.parametrize(
    ("temperature", "wind_speed", "expected"),
    [(0, 10, -3), (-10, 20, -18), (-20, 30, -33), (-40, 60, -64)],
)
def test_wind_chill_matches_the_published_table(temperature: float, wind_speed: float, expected: int) -> None:
    """The values are those of Environment Canada's wind chill table, which is in whole degrees."""
    assert round(wind_chill(temperature, wind_speed)) == expected


@pytest.mark.unit
@pytest.mark.parametrize(
    ("temperature", "humidity", "wind_speed", "expected"),
    [(20, 50, 2, 18.4), (30, 70, 0, 35.8), (15, 80, 10, 8.5)],
)
def test_steadman_when_warm(temperature: float, humidity: float, wind_speed: float, expected: float) -> None:
    """From 15 °C only Steadman counts."""
    assert apparent_temperature(temperature, humidity, wind_speed) == expected


@pytest.mark.unit
@pytest.mark.parametrize(("temperature", "wind_speed"), [(10, 5), (0, 10), (-10, 5), (-20, 4.8 / 3.6)])
def test_wind_chill_when_cold(temperature: float, wind_speed: float) -> None:
    """Up to 10 °C only the wind chill counts, whatever the humidity."""
    expected = round(wind_chill(temperature, wind_speed * 3.6), 1)
    assert apparent_temperature(temperature, 20, wind_speed) == expected
    assert apparent_temperature(temperature, 100, wind_speed) == expected


@pytest.mark.unit
def test_halfway_between_both_formulas() -> None:
    """At 12.5 °C both formulas count the same."""
    mean = (wind_chill(12.5, 18) + steadman_temperature(12.5, 80, 5)) / 2
    assert apparent_temperature(12.5, 80, 5) == round(mean, 1)


@pytest.mark.unit
@pytest.mark.parametrize("wind_speed", [0, 1, 5, 15])
def test_no_jump_when_the_temperature_changes(wind_speed: float) -> None:
    """A tenth of a degree more changes the value only slightly, across both limits of the transition."""
    values = [apparent_temperature(tenths / 10, 80, wind_speed) for tenths in range(-200, 351)]
    steps = [after - before for before, after in pairwise(values)]
    assert min(steps) > -0.35
    assert max(steps) < 0.35


@pytest.mark.unit
@pytest.mark.parametrize("temperature", [-20, 0, 9, 20])
def test_more_wind_never_feels_warmer(temperature: float) -> None:
    """From calm air on, each bit of wind makes it feel colder, without a jump at 4.8 km/h."""
    values = [apparent_temperature(temperature, 80, tenths / 36) for tenths in range(301)]
    steps = [after - before for before, after in pairwise(values)]
    assert max(steps) <= 0
    assert min(steps) > -0.25


@pytest.mark.unit
@pytest.mark.parametrize("temperature", [-20, 0, 10])
def test_calm_cold_air_feels_as_cold_as_it_is(temperature: float) -> None:
    """Without wind there is no wind chill."""
    assert apparent_temperature(temperature, 80, 0) == temperature


@pytest.mark.unit
@pytest.mark.parametrize(
    ("degrees", "expected"),
    [(0, "n"), (11.2, "n"), (11.25, "nne"), (90, "e"), (180, "s"), (270, "w"), (348.8, "n"), (360, "n"), (-90, "w")],
)
def test_compass_point(degrees: float, expected: str) -> None:
    """Each point covers 22.5 degrees around its own direction."""
    assert compass_point(degrees) == expected
