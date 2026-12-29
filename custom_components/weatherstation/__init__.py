"""
Weather station that combines existing sensors into one device and computes further values.

For more details about this integration, please refer to:
https://github.com/Waschdel/weatherstation
"""

from typing import TYPE_CHECKING

from homeassistant.const import Platform
from homeassistant.helpers import config_validation as cv

from .const import DOMAIN
from .coordinator import WeatherstationDataUpdateCoordinator, get_store
from .data import WeatherstationData
from .utils.card import async_register_card

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.typing import ConfigType

    from .data import WeatherstationConfigEntry

PLATFORMS: list[Platform] = [
    Platform.BINARY_SENSOR,
    Platform.SENSOR,
]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up what all weather stations share: the dashboard card."""
    await async_register_card(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: WeatherstationConfigEntry) -> None:
    """Set up a config entry: compute the first data, then follow the source sensors."""
    coordinator = WeatherstationDataUpdateCoordinator(hass, entry)
    entry.runtime_data = WeatherstationData(coordinator=coordinator)

    await coordinator.async_config_entry_first_refresh()
    coordinator.async_start_listening()
    entry.async_on_unload(coordinator.async_stop_listening)

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)


async def async_unload_entry(hass: HomeAssistant, entry: WeatherstationConfigEntry) -> None:
    """Unload a config entry and keep its histories."""
    await hass.config_entries.async_unload_platforms_or_raise(entry, PLATFORMS)
    coordinator = entry.runtime_data.coordinator
    coordinator.async_stop_listening()
    await coordinator.async_save()


async def async_remove_entry(hass: HomeAssistant, entry: WeatherstationConfigEntry) -> None:
    """Delete the stored histories together with the entry."""
    await get_store(hass, entry.entry_id).async_remove()
