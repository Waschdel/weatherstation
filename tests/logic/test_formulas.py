"""Tests for the stateless weather formulas."""

import pytest

from custom_components.weatherstation.logic.formulas import apparent_temperature, compass_point


@pytest.mark.unit
@pytest.mark.parametrize(
    ("temperature", "humidity", "wind_speed", "expected"),
    [(20, 50, 2, 18.4), (30, 70, 0, 36.1), (0, 80, 10, -9.6)],
)
def test_apparent_temperature(temperature: float, humidity: float, wind_speed: float, expected: float) -> None:
    """Humidity makes it feel warmer, wind colder."""
    assert apparent_temperature(temperature, humidity, wind_speed) == expected


@pytest.mark.unit
@pytest.mark.parametrize(
    ("degrees", "expected"),
    [(0, "n"), (11.2, "n"), (11.25, "nne"), (90, "e"), (180, "s"), (270, "w"), (348.8, "n"), (360, "n"), (-90, "w")],
)
def test_compass_point(degrees: float, expected: str) -> None:
    """Each point covers 22.5 degrees around its own direction."""
    assert compass_point(degrees) == expected
