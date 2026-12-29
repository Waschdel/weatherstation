"""Sensor platform for weatherstation."""

from typing import TYPE_CHECKING

from custom_components.weatherstation.const import DOMAIN
from custom_components.weatherstation.entity_utils.sources import async_available_descriptions
from homeassistant.const import Platform
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er

from .computed import ENTITY_DESCRIPTIONS as COMPUTED_DESCRIPTIONS
from .entity import WeatherstationSensor
from .measured import ENTITY_DESCRIPTIONS as MEASURED_DESCRIPTIONS

# Read-only platform: the coordinator hands over finished values.
PARALLEL_UPDATES = 0

if TYPE_CHECKING:
    from custom_components.weatherstation.data import WeatherstationConfigEntry
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddEntitiesCallback

SUGGESTED_UNIT_OPTIONS = f"{Platform.SENSOR}.private"

ENTITY_DESCRIPTIONS = (*MEASURED_DESCRIPTIONS, *COMPUTED_DESCRIPTIONS)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: WeatherstationConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the sensor platform."""
    coordinator = entry.runtime_data.coordinator
    descriptions = async_available_descriptions(hass, entry, Platform.SENSOR, ENTITY_DESCRIPTIONS)
    for description in descriptions:
        _async_apply_unit(hass, f"{entry.entry_id}_{description.key}", description.display_unit(coordinator.data))
    async_add_entities(WeatherstationSensor(coordinator, description) for description in descriptions)


@callback
def _async_apply_unit(hass: HomeAssistant, unique_id: str, unit: str | None) -> None:
    """
    Change the unit of a sensor that is already registered.

    Home Assistant stores a sensor's suggested unit when it first sees the sensor and ignores
    later ones. A unit the user set on the entity itself is kept elsewhere and still wins.
    """
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id(Platform.SENSOR, DOMAIN, unique_id)
    if unit is None or entity_id is None or (registry_entry := registry.async_get(entity_id)) is None:
        return
    options = registry_entry.options.get(SUGGESTED_UNIT_OPTIONS, {})
    if options.get("suggested_unit_of_measurement") != unit:
        registry.async_update_entity_options(
            entity_id, SUGGESTED_UNIT_OPTIONS, {**options, "suggested_unit_of_measurement": unit}
        )
