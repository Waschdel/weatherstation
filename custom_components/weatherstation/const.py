"""Constants for weatherstation."""

from logging import Logger, getLogger

LOGGER: Logger = getLogger(__package__)

DOMAIN = "weatherstation"

ATTR_PERIOD_HOURS = "period_hours"

CONF_DRY_AFTER_MINUTES = "dry_after_minutes"
CONF_PRESSURE_CHANGE_HOURS = "pressure_change_hours"

DEFAULT_DRY_AFTER_MINUTES = 15
DEFAULT_PRESSURE_CHANGE_HOURS = 3
