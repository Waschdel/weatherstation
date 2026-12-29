"""Schema for selecting the units of a weather station."""

from collections.abc import Mapping
from typing import TYPE_CHECKING

import probatio

from custom_components.weatherstation.utils.units import TARGET_UNITS, default_unit, unit_key
from homeassistant.helpers import selector

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant


def get_units_schema(hass: HomeAssistant, sources: Mapping[str, str]) -> probatio.Schema:
    """
    Build the schema with one unit per selected source that offers a choice.

    Args:
        hass: The Home Assistant instance.
        sources: The selected entity ID per source.

    Returns:
        The probatio schema, without fields when no source offers a choice.

    """
    return probatio.Schema(
        {
            probatio.Required(
                unit_key(source), default=default_unit(hass, source, sources[source])
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(options=list(units), mode=selector.SelectSelectorMode.DROPDOWN),
            )
            for source, units in TARGET_UNITS.items()
            if source in sources
        },
    )


__all__ = ["get_units_schema"]
