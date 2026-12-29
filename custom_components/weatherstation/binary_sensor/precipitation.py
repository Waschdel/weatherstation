"""Precipitation binary sensor for weatherstation."""

from collections.abc import Callable
from dataclasses import dataclass

from custom_components.weatherstation.entity import WeatherstationEntity
from custom_components.weatherstation.entity_utils.sources import WeatherstationEntityDescription
from custom_components.weatherstation.logic import Source, WeatherData
from homeassistant.components.binary_sensor import BinarySensorEntity, BinarySensorEntityDescription
from homeassistant.components.binary_sensor.const import BinarySensorDeviceClass


@dataclass(frozen=True, kw_only=True)
class WeatherstationBinarySensorEntityDescription(BinarySensorEntityDescription, WeatherstationEntityDescription):
    """Describes a binary sensor and how to read it from coordinator data."""

    value_fn: Callable[[WeatherData], bool | None]


ENTITY_DESCRIPTIONS: tuple[WeatherstationBinarySensorEntityDescription, ...] = (
    WeatherstationBinarySensorEntityDescription(
        key="precipitation_active",
        translation_key="precipitation_active",
        sources=(Source.PRECIPITATION,),
        device_class=BinarySensorDeviceClass.MOISTURE,
        value_fn=lambda data: data.precipitation_active,
    ),
)


class WeatherstationBinarySensor(BinarySensorEntity, WeatherstationEntity):
    """Binary sensor backed by one value in the coordinator data."""

    entity_description: WeatherstationBinarySensorEntityDescription

    @property
    def is_on(self) -> bool | None:
        """Return the value read from coordinator data."""
        return self.entity_description.value_fn(self.coordinator.data)
