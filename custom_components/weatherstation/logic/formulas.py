"""Stateless weather formulas."""

import math

COMPASS_POINTS = (
    "n",
    "nne",
    "ne",
    "ene",
    "e",
    "ese",
    "se",
    "sse",
    "s",
    "ssw",
    "sw",
    "wsw",
    "w",
    "wnw",
    "nw",
    "nnw",
)


def apparent_temperature(temperature: float, humidity: float, wind_speed: float) -> float:
    """
    Compute how warm the air feels, from vapour pressure and wind.

    Args:
        temperature: Air temperature in °C.
        humidity: Relative humidity in percent.
        wind_speed: Wind speed in m/s.

    Returns:
        The apparent temperature in °C, rounded to one decimal.

    """
    vapour_pressure = humidity / 100 * 6.105 * math.exp(17.27 * temperature / (237.7 + temperature))
    return round(temperature + 0.348 * vapour_pressure - 0.7 * wind_speed - 4.25, 1)


def compass_point(degrees: float) -> str:
    """
    Name the compass point closest to a direction.

    Returns:
        One of COMPASS_POINTS.

    """
    sector = 360 / len(COMPASS_POINTS)
    return COMPASS_POINTS[math.floor(degrees % 360 / sector + 0.5) % len(COMPASS_POINTS)]
