"""Reading what Home Assistant already recorded about a source sensor."""

from datetime import datetime, timedelta
from typing import TYPE_CHECKING

from sqlalchemy.exc import SQLAlchemyError

from custom_components.weatherstation.const import LOGGER
from custom_components.weatherstation.logic import Source
from custom_components.weatherstation.utils.readings import read_source
from homeassistant.components.recorder import DOMAIN as RECORDER_DOMAIN, get_instance, history
from homeassistant.helpers.recorder import async_migration_in_progress
from homeassistant.util import dt as dt_util

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant


async def async_recorded_readings(
    hass: HomeAssistant,
    source: Source,
    entity_id: str,
    start: datetime,
    end: datetime,
) -> list[tuple[datetime, float | None]] | None:
    """
    Read a source sensor's recorded states in the unit the computations expect.

    Returns:
        The readings in order, None marking times without a value. Empty when nothing was
        recorded, None when the recorder cannot answer right now.

    """
    if RECORDER_DOMAIN not in hass.config.components:
        return []
    if async_migration_in_progress(hass):
        return None
    try:
        states = await get_instance(hass).async_add_executor_job(
            history.state_changes_during_period,
            hass,
            dt_util.as_utc(start),
            dt_util.as_utc(end),
            entity_id,
        )
    except SQLAlchemyError as exception:
        LOGGER.warning("Could not read the history of %s, starting without it: %s", entity_id, exception)
        return None
    return [
        (dt_util.as_local(max(state.last_updated, dt_util.as_utc(start))), read_source(source, state))
        for state in states.get(entity_id, [])
    ]


def history_start(source: Source, now: datetime) -> datetime | None:
    """
    Tell how much history a source can use.

    Returns:
        The beginning of the period, or None for a source only its current value matters of.

    """
    match source:
        case Source.TEMPERATURE | Source.PRESSURE:
            return dt_util.as_local(dt_util.as_utc(now) - timedelta(hours=24))
        case Source.PRECIPITATION:
            monday = dt_util.start_of_local_day(now.date() - timedelta(days=now.weekday()))
            yesterday = dt_util.start_of_local_day(now.date() - timedelta(days=1))
            return min(monday, yesterday)
        case _:
            return None
