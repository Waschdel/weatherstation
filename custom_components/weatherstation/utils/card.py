"""Provide the dashboard card to the Home Assistant frontend."""

from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

CARD_DIRECTORY = Path(__file__).parent.parent / "frontend"
CARD_FILE = "weatherstation-card.js"
CARD_URL_PATH = "/weatherstation_card"


async def async_register_card(hass: HomeAssistant) -> None:
    """Serve the card and load it on every dashboard, so that no resource has to be added by hand."""
    await hass.http.async_register_static_paths([StaticPathConfig(CARD_URL_PATH, str(CARD_DIRECTORY))])
    # Browsers keep static files for a month; the hash makes them fetch a changed card.
    content = await hass.async_add_executor_job((CARD_DIRECTORY / CARD_FILE).read_bytes)
    add_extra_js_url(hass, f"{CARD_URL_PATH}/{CARD_FILE}?hash={sha256(content).hexdigest()[:8]}")
