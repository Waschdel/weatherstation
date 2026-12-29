"""Checks that the selected source sensors can be used."""

from collections.abc import Mapping
from typing import TYPE_CHECKING

from custom_components.weatherstation.logic import Source
from custom_components.weatherstation.utils.readings import has_supported_unit, has_value, parse_number
from homeassistant.core import callback

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant


@callback
def validate_sources(hass: HomeAssistant, sources: Mapping[str, str]) -> dict[str, str]:
    """
    Check the selected sensors.

    A sensor without a value right now is accepted, because it may only be offline.

    Args:
        hass: The Home Assistant instance.
        sources: The selected entity ID per source.

    Returns:
        The errors for the form, empty when everything can be used.

    """
    if not sources:
        return {"base": "no_sources"}

    errors: dict[str, str] = {}
    for source, entity_id in sources.items():
        state = hass.states.get(entity_id)
        if state is None or not has_value(state):
            continue
        if parse_number(state) is None:
            errors[source] = "not_numeric"
        elif not has_supported_unit(Source(source), state):
            errors[source] = "unsupported_unit"
    return errors
