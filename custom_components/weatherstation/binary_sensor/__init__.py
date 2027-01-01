"""Binary sensor platform for weatherstation."""

from typing import TYPE_CHECKING

from custom_components.weatherstation.entity_utils.sources import async_available_descriptions
from homeassistant.const import Platform

from .precipitation import ENTITY_DESCRIPTIONS, WeatherstationBinarySensor

# Read-only platform: the coordinator hands over finished values.
PARALLEL_UPDATES = 0

if TYPE_CHECKING:
    from custom_components.weatherstation.data import WeatherstationConfigEntry
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddEntitiesCallback


async def async_setup_entry(
    hass: HomeAssistant,
    entry: WeatherstationConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the binary_sensor platform."""
    async_add_entities(
        WeatherstationBinarySensor(entry.runtime_data.coordinator, description)
        for description in async_available_descriptions(hass, entry, Platform.BINARY_SENSOR, ENTITY_DESCRIPTIONS)
    )
