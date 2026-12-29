"""Runtime data types for weatherstation."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry

    from .coordinator import WeatherstationDataUpdateCoordinator


type WeatherstationConfigEntry = ConfigEntry[WeatherstationData]


@dataclass
class WeatherstationData:
    """Runtime data stored on the config entry after a successful setup."""

    coordinator: WeatherstationDataUpdateCoordinator
