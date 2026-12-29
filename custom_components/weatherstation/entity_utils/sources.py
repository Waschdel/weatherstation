"""Choosing the entities a station can offer from the sources it has."""

from collections.abc import Iterable
from dataclasses import dataclass
from typing import TYPE_CHECKING

from custom_components.weatherstation.logic import Source
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity import EntityDescription

if TYPE_CHECKING:
    from custom_components.weatherstation.data import WeatherstationConfigEntry
    from homeassistant.const import Platform
    from homeassistant.core import HomeAssistant


@dataclass(frozen=True, kw_only=True)
class WeatherstationEntityDescription(EntityDescription):
    """Describes an entity and the sources it needs."""

    sources: tuple[Source, ...]


@callback
def async_available_descriptions[_DescriptionT: WeatherstationEntityDescription](
    hass: HomeAssistant,
    entry: WeatherstationConfigEntry,
    platform: Platform,
    descriptions: Iterable[_DescriptionT],
) -> list[_DescriptionT]:
    """
    Select the descriptions whose sources are all configured.

    Entities left over from sources that were removed since are deleted from the registry.

    Returns:
        The descriptions to create entities for.

    """
    available = [
        description for description in descriptions if all(source in entry.data for source in description.sources)
    ]
    unique_ids = {f"{entry.entry_id}_{description.key}" for description in available}
    registry = er.async_get(hass)
    for registry_entry in er.async_entries_for_config_entry(registry, entry.entry_id):
        if registry_entry.domain == platform and registry_entry.unique_id not in unique_ids:
            registry.async_remove(registry_entry.entity_id)
    return available
