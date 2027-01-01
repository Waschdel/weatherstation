"""The units a weather station can show its values in."""

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any

from custom_components.weatherstation.logic import Source
from homeassistant.const import (
    ATTR_UNIT_OF_MEASUREMENT,
    UnitOfPrecipitationDepth,
    UnitOfPressure,
    UnitOfSpeed,
    UnitOfTemperature,
    UnitOfVolumetricFlux,
)

from .readings import SOURCE_UNITS

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

TARGET_UNITS: dict[Source, tuple[str, ...]] = {
    Source.TEMPERATURE: (UnitOfTemperature.CELSIUS, UnitOfTemperature.FAHRENHEIT, UnitOfTemperature.KELVIN),
    Source.PRESSURE: (
        UnitOfPressure.HPA,
        UnitOfPressure.MBAR,
        UnitOfPressure.KPA,
        UnitOfPressure.BAR,
        UnitOfPressure.MMHG,
        UnitOfPressure.INHG,
        UnitOfPressure.PSI,
    ),
    Source.PRECIPITATION: (
        UnitOfPrecipitationDepth.MILLIMETERS,
        UnitOfPrecipitationDepth.CENTIMETERS,
        UnitOfPrecipitationDepth.INCHES,
    ),
    Source.WIND_SPEED: (
        UnitOfSpeed.METERS_PER_SECOND,
        UnitOfSpeed.KILOMETERS_PER_HOUR,
        UnitOfSpeed.MILES_PER_HOUR,
        UnitOfSpeed.KNOTS,
        UnitOfSpeed.FEET_PER_SECOND,
        UnitOfSpeed.BEAUFORT,
    ),
}


DEFAULT_DISPLAY_PRECISION = 1
DISPLAY_PRECISION: dict[str, int] = {
    UnitOfPressure.KPA: 2,
    UnitOfPressure.BAR: 4,
    UnitOfPressure.INHG: 2,
    UnitOfPressure.PSI: 2,
    UnitOfPrecipitationDepth.CENTIMETERS: 2,
    UnitOfPrecipitationDepth.INCHES: 2,
    UnitOfVolumetricFlux.INCHES_PER_HOUR: 2,
}


def unit_key(source: Source) -> str:
    """
    Name the option that holds the unit of a source.

    Returns:
        The key in the entry's options.

    """
    return f"{source}_unit"


def selected_units(options: Mapping[str, Any]) -> dict[Source, str]:
    """
    Read the units the user selected.

    Returns:
        The unit per source, without those never selected.

    """
    return {source: options[unit_key(source)] for source in TARGET_UNITS if unit_key(source) in options}


def default_unit(hass: HomeAssistant, source: Source, entity_id: str) -> str:
    """
    Suggest a unit for a source.

    Returns:
        The unit the sensor reports itself, or the native one when that is not offered.

    """
    state = hass.states.get(entity_id)
    unit = state.attributes.get(ATTR_UNIT_OF_MEASUREMENT) if state else None
    return unit if unit in TARGET_UNITS[source] else SOURCE_UNITS[source].native
