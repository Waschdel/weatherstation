"""Data model the coordinator hands to the entities."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import StrEnum


class Source(StrEnum):
    """Measurements a weather station can be built from."""

    TEMPERATURE = "temperature"
    HUMIDITY = "humidity"
    PRESSURE = "pressure"
    PRECIPITATION = "precipitation"
    WIND_SPEED = "wind_speed"
    WIND_DIRECTION = "wind_direction"


@dataclass(frozen=True, kw_only=True)
class WeatherData:
    """
    Snapshot of every measured and computed value; None means not known right now.

    Values are in °C, %, hPa, mm, mm/h, m/s and degrees. `display_units` holds the unit
    each source's values are to be shown in; converting to it is up to Home Assistant.
    """

    temperature: float | None = None
    humidity: float | None = None
    pressure: float | None = None
    precipitation: float | None = None
    wind_speed: float | None = None
    wind_direction: float | None = None

    apparent_temperature: float | None = None
    temperature_min: float | None = None
    temperature_max: float | None = None
    pressure_change: float | None = None
    precipitation_rate: float | None = None
    precipitation_today: float | None = None
    precipitation_yesterday: float | None = None
    precipitation_week: float | None = None
    precipitation_active: bool | None = None
    wind_direction_name: str | None = None

    display_units: Mapping[Source, str] = field(default_factory=dict)
