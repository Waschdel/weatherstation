"""Reading a source sensor's state in the unit the computations expect."""

from collections.abc import Set as AbstractSet
from dataclasses import dataclass
import math

from custom_components.weatherstation.logic import Source
from homeassistant.const import (
    ATTR_UNIT_OF_MEASUREMENT,
    DEGREE,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
    UnitOfPrecipitationDepth,
    UnitOfPressure,
    UnitOfRatio,
    UnitOfSpeed,
    UnitOfTemperature,
)
from homeassistant.core import State
from homeassistant.util.unit_conversion import (
    BaseUnitConverter,
    DistanceConverter,
    PressureConverter,
    SpeedConverter,
    TemperatureConverter,
)


@dataclass(frozen=True)
class SourceUnit:
    """The unit a source is computed in, and the units it may report."""

    native: str
    accepted: AbstractSet[str | None]
    converter: type[BaseUnitConverter] | None = None


SOURCE_UNITS: dict[Source, SourceUnit] = {
    Source.TEMPERATURE: SourceUnit(UnitOfTemperature.CELSIUS, set(UnitOfTemperature), TemperatureConverter),
    Source.HUMIDITY: SourceUnit(UnitOfRatio.PERCENTAGE, {UnitOfRatio.PERCENTAGE}),
    Source.PRESSURE: SourceUnit(UnitOfPressure.HPA, set(UnitOfPressure), PressureConverter),
    Source.PRECIPITATION: SourceUnit(
        UnitOfPrecipitationDepth.MILLIMETERS, set(UnitOfPrecipitationDepth), DistanceConverter
    ),
    Source.WIND_SPEED: SourceUnit(UnitOfSpeed.METERS_PER_SECOND, set(UnitOfSpeed), SpeedConverter),
    Source.WIND_DIRECTION: SourceUnit(DEGREE, {DEGREE, None}),
}


def has_value(state: State | None) -> bool:
    """
    Tell whether a source currently reports anything.

    Returns:
        False while the entity is missing, unavailable or unknown.

    """
    return state is not None and state.state not in {STATE_UNAVAILABLE, STATE_UNKNOWN}


def has_supported_unit(source: Source, state: State) -> bool:
    """
    Check the unit a source reports.

    Returns:
        True when the value can be converted.

    """
    return state.attributes.get(ATTR_UNIT_OF_MEASUREMENT) in SOURCE_UNITS[source].accepted


def parse_number(state: State) -> float | None:
    """
    Parse a state as a number.

    Returns:
        The finite number, or None when the state is not one.

    """
    try:
        value = float(state.state)
    except ValueError:
        return None
    return value if math.isfinite(value) else None


def read_source(source: Source, state: State | None) -> float | None:
    """
    Read a source in its native unit.

    Returns:
        The converted value, or None when the source has no usable one.

    """
    if state is None or not has_value(state) or not has_supported_unit(source, state):
        return None
    value = parse_number(state)
    unit = SOURCE_UNITS[source]
    if value is None or unit.converter is None:
        return value
    return unit.converter.convert(value, state.attributes[ATTR_UNIT_OF_MEASUREMENT], unit.native)
