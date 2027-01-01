"""Config flow schemas for the user and reconfigure steps."""

from collections.abc import Iterable
from typing import Any

import probatio

from custom_components.weatherstation.logic import Source
from custom_components.weatherstation.utils.readings import SOURCE_UNITS
from homeassistant.components.sensor import DOMAIN as SENSOR_DOMAIN, SensorDeviceClass
from homeassistant.const import CONF_NAME
from homeassistant.helpers import selector

from .options import get_options_schema

DEFAULT_NAME = "Weatherstation"

DEVICE_CLASSES: dict[Source, list[str]] = {
    Source.TEMPERATURE: [SensorDeviceClass.TEMPERATURE],
    Source.HUMIDITY: [SensorDeviceClass.HUMIDITY],
    Source.PRESSURE: [SensorDeviceClass.ATMOSPHERIC_PRESSURE, SensorDeviceClass.PRESSURE],
    Source.PRECIPITATION: [SensorDeviceClass.PRECIPITATION],
    Source.WIND_SPEED: [SensorDeviceClass.WIND_SPEED, SensorDeviceClass.SPEED],
    Source.WIND_DIRECTION: [SensorDeviceClass.WIND_DIRECTION],
}


def _source_selector(source: Source, exclude: Iterable[str]) -> selector.EntitySelector:
    """
    Offer sensors with a matching device class, and those that only have a matching unit.

    Returns:
        The selector for one source sensor.

    """
    units = sorted(unit for unit in SOURCE_UNITS[source].accepted if unit is not None)
    return selector.EntitySelector(
        selector.EntitySelectorConfig(
            filter=[
                selector.EntityWithDeviceFilterSelectorConfig(
                    domain=SENSOR_DOMAIN, device_class=DEVICE_CLASSES[source]
                ),
                selector.EntityWithDeviceFilterSelectorConfig(domain=SENSOR_DOMAIN, unit_of_measurement=units),
            ],
            exclude_entities=list(exclude),
        ),
    )


def get_sources_schema(exclude: Iterable[str] = ()) -> probatio.Schema:
    """
    Build the schema that selects the source sensors.

    Args:
        exclude: Entity IDs not to offer, such as the station's own.

    Returns:
        The probatio schema with one optional field per source.

    """
    exclude = list(exclude)
    return probatio.Schema({probatio.Optional(source.value): _source_selector(source, exclude) for source in Source})


def get_user_schema() -> probatio.Schema:
    """
    Build the schema for the user step.

    Returns:
        The probatio schema with the name, the sources and the options.

    """
    fields: dict[Any, Any] = {probatio.Required(CONF_NAME, default=DEFAULT_NAME): selector.TextSelector()}
    return probatio.Schema({**fields, **get_sources_schema().schema, **get_options_schema().schema})


__all__ = [
    "get_sources_schema",
    "get_user_schema",
]
