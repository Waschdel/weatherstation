"""Sensor entity for weatherstation."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import TYPE_CHECKING

from custom_components.weatherstation.entity import WeatherstationEntity
from custom_components.weatherstation.entity_utils.sources import WeatherstationEntityDescription
from custom_components.weatherstation.logic import Source, WeatherData
from custom_components.weatherstation.utils.units import DEFAULT_DISPLAY_PRECISION, DISPLAY_PRECISION
from homeassistant.components.sensor import SensorEntity, SensorEntityDescription
from homeassistant.helpers.typing import StateType

if TYPE_CHECKING:
    from custom_components.weatherstation.coordinator import WeatherstationDataUpdateCoordinator


@dataclass(frozen=True, kw_only=True)
class WeatherstationSensorEntityDescription(SensorEntityDescription, WeatherstationEntityDescription):
    """Describes a sensor, how to read it, and whose unit it is shown in."""

    value_fn: Callable[[WeatherData], StateType]
    unit_source: Source | None = None
    unit_map: Mapping[str, str] | None = None
    attributes_fn: Callable[[WeatherstationDataUpdateCoordinator], dict[str, StateType]] | None = None

    def display_unit(self, data: WeatherData) -> str | None:
        """
        Determine the unit to show the value in.

        Returns:
            The unit that follows from the source's, or None to leave it to Home Assistant.

        """
        if self.unit_source is None or (unit := data.display_units.get(self.unit_source)) is None:
            return None
        return unit if self.unit_map is None else self.unit_map[unit]


class WeatherstationSensor(SensorEntity, WeatherstationEntity):
    """Sensor backed by one value in the coordinator data."""

    entity_description: WeatherstationSensorEntityDescription

    def __init__(
        self,
        coordinator: WeatherstationDataUpdateCoordinator,
        entity_description: WeatherstationSensorEntityDescription,
    ) -> None:
        """Initialize the sensor with the unit selected for its source."""
        super().__init__(coordinator, entity_description)
        unit = entity_description.display_unit(coordinator.data)
        self._attr_suggested_unit_of_measurement = unit
        # Home Assistant applies the precision to the suggested unit as it is, without scaling it.
        if unit is not None:
            self._attr_suggested_display_precision = DISPLAY_PRECISION.get(unit, DEFAULT_DISPLAY_PRECISION)

    @property
    def native_value(self) -> StateType:
        """Return the value read from coordinator data."""
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, StateType] | None:
        """Return what is needed to interpret the value."""
        if self.entity_description.attributes_fn is None:
            return None
        return self.entity_description.attributes_fn(self.coordinator)
