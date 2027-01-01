"""Data update coordinator for weatherstation."""

from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any

from custom_components.weatherstation.const import (
    CONF_DRY_AFTER_MINUTES,
    CONF_PRESSURE_CHANGE_HOURS,
    DEFAULT_DRY_AFTER_MINUTES,
    DEFAULT_PRESSURE_CHANGE_HOURS,
    DOMAIN,
    LOGGER,
)
from custom_components.weatherstation.logic import Source, WeatherData, WeatherStation
from custom_components.weatherstation.utils.readings import has_supported_unit, has_value, read_source
from custom_components.weatherstation.utils.units import selected_units
from homeassistant.const import ATTR_UNIT_OF_MEASUREMENT
from homeassistant.core import callback
from homeassistant.helpers.event import (
    async_track_entity_registry_updated_event,
    async_track_state_change_event,
    async_track_time_change,
)
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util

from .recorded import async_recorded_readings, history_start

if TYPE_CHECKING:
    from collections.abc import Callable

    from custom_components.weatherstation.data import WeatherstationConfigEntry
    from homeassistant.core import Event, EventStateChangedData, HomeAssistant, State
    from homeassistant.helpers.entity_registry import EventEntityRegistryUpdatedData

SAVE_DELAY = timedelta(minutes=15).total_seconds()
STORAGE_VERSION = 1


def get_store(hass: HomeAssistant, entry_id: str) -> Store[dict[str, Any]]:
    """
    Return the store that keeps one entry's histories across restarts.

    Returns:
        The store, not yet loaded.

    """
    return Store(hass, STORAGE_VERSION, f"{DOMAIN}.{entry_id}")


class WeatherstationDataUpdateCoordinator(DataUpdateCoordinator[WeatherData]):
    """Watch the source sensors and recompute the station whenever one changes or a minute passes."""

    config_entry: WeatherstationConfigEntry

    def __init__(self, hass: HomeAssistant, config_entry: WeatherstationConfigEntry) -> None:
        """Set up the coordinator for one config entry."""
        super().__init__(
            hass,
            LOGGER,
            name=DOMAIN,
            config_entry=config_entry,
            update_interval=None,
            always_update=False,
        )
        self._entity_ids: dict[Source, str] = {
            source: config_entry.data[source] for source in Source if source in config_entry.data
        }
        self._source_units: dict[Source, str] = {}
        self._selected_units = selected_units(config_entry.options)
        self.pressure_change_hours: int = config_entry.options.get(
            CONF_PRESSURE_CHANGE_HOURS, DEFAULT_PRESSURE_CHANGE_HOURS
        )
        self._station = WeatherStation(
            pressure_hours=self.pressure_change_hours,
            dry_after=timedelta(
                minutes=config_entry.options.get(CONF_DRY_AFTER_MINUTES, DEFAULT_DRY_AFTER_MINUTES),
            ),
        )
        self._store = get_store(hass, config_entry.entry_id)
        self._unread: set[Source] = set()
        self._save_pending = False
        self._unsubscribe: list[Callable[[], None]] = []

    async def _async_setup(self) -> None:
        """
        Restore the histories, and take those of new source sensors from Home Assistant's recorder.

        A source whose recorded history could not be read is tried again at the next setup.
        """
        stored = await self._store.async_load() or {"entity_ids": {}, "histories": {}}
        known = {
            source for source, entity_id in self._entity_ids.items() if stored["entity_ids"].get(source) == entity_id
        }
        unread = set(stored.get("unread", []))
        now = dt_util.now()
        recorded: dict[Source, list[tuple[datetime, float | None]]] = {}
        for source, entity_id in self._entity_ids.items():
            start = history_start(source, now)
            if start is None or (source in known and source not in unread):
                continue
            readings = await async_recorded_readings(self.hass, source, entity_id, start, now)
            if readings is None:
                self._unread.add(source)
            elif readings:
                recorded[source] = readings
        self._station.load(
            {
                source: history
                for source, history in stored["histories"].items()
                if source in known and source not in recorded
            }
        )
        for source, readings in recorded.items():
            self._station.replay(source, readings, now)
            LOGGER.debug("Took over %d recorded states of %s", len(readings), self._entity_ids[source])

    async def _async_update_data(self) -> WeatherData:
        """
        Read every source sensor.

        Returns:
            The snapshot entities read from.

        """
        now = dt_util.now()
        for source, entity_id in self._entity_ids.items():
            self._read(source, self.hass.states.get(entity_id), now)
        self._station.advance(now)
        return self._snapshot(now)

    @callback
    def async_start_listening(self) -> None:
        """Follow the source sensors, their registry entries and the clock."""
        entity_ids = set(self._entity_ids.values())
        self._unsubscribe = [
            async_track_state_change_event(self.hass, entity_ids, self._handle_state_change),
            async_track_entity_registry_updated_event(self.hass, entity_ids, self._handle_registry_update),
            async_track_time_change(self.hass, self._handle_minute, second=0),
        ]

    @callback
    def async_stop_listening(self) -> None:
        """Stop following; does nothing when already stopped."""
        while self._unsubscribe:
            self._unsubscribe.pop()()

    async def async_save(self) -> None:
        """Write the histories now, replacing any delayed write."""
        await self._store.async_save(self._data_to_store())

    def _read(self, source: Source, state: State | None, now: datetime) -> None:
        value = read_source(source, state)
        if value is None and state is not None and has_value(state):
            LOGGER.debug(
                "Ignoring %s: %s %s is not usable as %s",
                state.entity_id,
                state.state,
                state.attributes.get(ATTR_UNIT_OF_MEASUREMENT),
                source,
            )
        if state is not None and has_supported_unit(source, state):
            unit = state.attributes.get(ATTR_UNIT_OF_MEASUREMENT)
            if unit is not None:
                self._source_units[source] = unit
        self._station.update(source, value, now)

    @callback
    def _handle_state_change(self, event: Event[EventStateChangedData]) -> None:
        now = dt_util.now()
        for source, entity_id in self._entity_ids.items():
            if entity_id == event.data["entity_id"]:
                self._read(source, event.data["new_state"], now)
        self._publish(now)

    @callback
    def _handle_minute(self, _now: datetime) -> None:
        now = dt_util.now()
        self._station.advance(now)
        self._publish(now)

    @callback
    def _handle_registry_update(self, event: Event[EventEntityRegistryUpdatedData]) -> None:
        """Keep following a source sensor whose entity ID was changed."""
        if event.data["action"] != "update" or "old_entity_id" not in event.data:
            return
        old_entity_id, new_entity_id = event.data["old_entity_id"], event.data["entity_id"]
        self._entity_ids = {
            source: new_entity_id if entity_id == old_entity_id else entity_id
            for source, entity_id in self._entity_ids.items()
        }
        self.hass.config_entries.async_update_entry(
            self.config_entry,
            data={**self.config_entry.data, **self._entity_ids},
        )
        self.hass.config_entries.async_schedule_reload(self.config_entry.entry_id)

    def _snapshot(self, now: datetime) -> WeatherData:
        return self._station.snapshot(now, {**self._source_units, **self._selected_units})

    def _publish(self, now: datetime) -> None:
        """Hand a changed snapshot to the entities and have the histories written within SAVE_DELAY."""
        data = self._snapshot(now)
        if data != self.data:
            self.async_set_updated_data(data)
        # A repeated async_delay_save postpones the write, so only one is ever requested.
        if not self._save_pending:
            self._save_pending = True
            self._store.async_delay_save(self._data_to_store, SAVE_DELAY)

    @callback
    def _data_to_store(self) -> dict[str, Any]:
        self._save_pending = False
        return {
            "entity_ids": dict(self._entity_ids),
            "unread": sorted(self._unread),
            "histories": self._station.dump(),
        }
