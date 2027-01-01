"""Options flow schemas."""

import probatio

from custom_components.weatherstation.const import (
    CONF_DRY_AFTER_MINUTES,
    CONF_PRESSURE_CHANGE_HOURS,
    DEFAULT_DRY_AFTER_MINUTES,
    DEFAULT_PRESSURE_CHANGE_HOURS,
)
from custom_components.weatherstation.logic.station import MAX_PRESSURE_HOURS
from homeassistant.const import UnitOfTime
from homeassistant.helpers import selector

MAX_DRY_AFTER_MINUTES = 180


def _whole_number(maximum: int, unit: str) -> probatio.All:
    """
    Build a number box from 1 up to a maximum.

    Returns:
        A validator that yields an integer.

    """
    return probatio.All(
        selector.NumberSelector(
            selector.NumberSelectorConfig(
                min=1,
                max=maximum,
                step=1,
                unit_of_measurement=unit,
                mode=selector.NumberSelectorMode.BOX,
            ),
        ),
        probatio.Coerce(int),
    )


def get_options_schema() -> probatio.Schema:
    """
    Build the schema for the values that can be tuned after setup.

    Returns:
        The probatio schema for the options form.

    """
    return probatio.Schema(
        {
            probatio.Required(
                CONF_PRESSURE_CHANGE_HOURS,
                default=DEFAULT_PRESSURE_CHANGE_HOURS,
            ): _whole_number(MAX_PRESSURE_HOURS, UnitOfTime.HOURS),
            probatio.Required(
                CONF_DRY_AFTER_MINUTES,
                default=DEFAULT_DRY_AFTER_MINUTES,
            ): _whole_number(MAX_DRY_AFTER_MINUTES, UnitOfTime.MINUTES),
        },
    )


__all__ = ["get_options_schema"]
