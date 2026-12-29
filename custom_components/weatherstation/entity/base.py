"""Base entity class for weatherstation."""

from typing import TYPE_CHECKING

from custom_components.weatherstation.coordinator import WeatherstationDataUpdateCoordinator
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

if TYPE_CHECKING:
    from homeassistant.helpers.entity import EntityDescription


class WeatherstationEntity(CoordinatorEntity[WeatherstationDataUpdateCoordinator]):
    """
    Base entity providing device info and unique ID.

    The unique ID is `{entry_id}_{key}`: a station combined from other sensors has no
    identifier of its own.
    """

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: WeatherstationDataUpdateCoordinator,
        entity_description: EntityDescription,
    ) -> None:
        """Initialize the entity."""
        super().__init__(coordinator)
        self.entity_description = entity_description
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_{entity_description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(coordinator.config_entry.domain, coordinator.config_entry.entry_id)},
            name=coordinator.config_entry.title,
            manufacturer="Weatherstation",
            model="Virtual weather station",
            entry_type=DeviceEntryType.SERVICE,
        )
