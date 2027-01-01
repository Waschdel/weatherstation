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


KMH_PER_MS = 3.6

# JAG/TI wind chill is defined up to 10 °C and from 4.8 km/h.
WIND_CHILL_MAX_TEMPERATURE = 10.0
WIND_CHILL_MIN_WIND_SPEED = 4.8
STEADMAN_MIN_TEMPERATURE = 15.0


def steadman_temperature(temperature: float, humidity: float, wind_speed: float) -> float:
    """
    Compute the apparent temperature after Steadman, in the version without solar radiation.

    Args:
        temperature: Air temperature in °C.
        humidity: Relative humidity in percent.
        wind_speed: Wind speed in m/s.

    Returns:
        The apparent temperature in °C.

    """
    vapour_pressure = humidity / 100 * 6.105 * math.exp(17.27 * temperature / (237.7 + temperature))
    return temperature + 0.33 * vapour_pressure - 0.7 * wind_speed - 4.0


def wind_chill(temperature: float, wind_speed: float) -> float:
    """
    Compute the wind chill temperature after JAG/TI.

    The equation is not made for less than 4.8 km/h. There the result runs straight from the air
    temperature, which is what calm air feels like, to the first valid value.

    Args:
        temperature: Air temperature in °C.
        wind_speed: Wind speed in km/h.

    Returns:
        The wind chill temperature in °C.

    """
    wind_factor = max(wind_speed, WIND_CHILL_MIN_WIND_SPEED) ** 0.16
    chill = 13.12 + 0.6215 * temperature - 11.37 * wind_factor + 0.3965 * temperature * wind_factor
    return temperature + (chill - temperature) * min(1.0, wind_speed / WIND_CHILL_MIN_WIND_SPEED)


def apparent_temperature(temperature: float, humidity: float, wind_speed: float) -> float:
    """
    Compute how warm the air feels: wind chill when it is cold, Steadman when it is warm.

    The two differ by several degrees where they meet, so one gradually replaces the other from
    10 to 15 °C.

    Args:
        temperature: Air temperature in °C.
        humidity: Relative humidity in percent.
        wind_speed: Wind speed in m/s.

    Returns:
        The apparent temperature in °C, rounded to one decimal.

    """
    cold = (STEADMAN_MIN_TEMPERATURE - temperature) / (STEADMAN_MIN_TEMPERATURE - WIND_CHILL_MAX_TEMPERATURE)
    share = min(1.0, max(0.0, cold))
    chill = wind_chill(temperature, wind_speed * KMH_PER_MS)
    return round(share * chill + (1 - share) * steadman_temperature(temperature, humidity, wind_speed), 1)


def compass_point(degrees: float) -> str:
    """
    Name the compass point closest to a direction.

    Returns:
        One of COMPASS_POINTS.

    """
    sector = 360 / len(COMPASS_POINTS)
    return COMPASS_POINTS[math.floor(degrees % 360 / sector + 0.5) % len(COMPASS_POINTS)]
