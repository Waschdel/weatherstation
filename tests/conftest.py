"""Shared fixtures for the weatherstation tests."""

from collections.abc import Generator
import logging

import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.weatherstation.const import DOMAIN
from custom_components.weatherstation.logic import Source
from homeassistant.const import ATTR_UNIT_OF_MEASUREMENT
from homeassistant.core import HomeAssistant

SOURCES = {source.value: f"sensor.source_{source}" for source in Source}
SOURCE_STATES = {
    "temperature": ("20", "°C"),
    "humidity": ("50", "%"),
    "pressure": ("1013", "hPa"),
    "precipitation": ("100", "mm"),
    "wind_speed": ("7.2", "km/h"),
    "wind_direction": ("45", "°"),
}


def pytest_configure(config: pytest.Config) -> None:
    """Tolerate an aiohttp warning of Home Assistant's own http component, which the card depends on."""
    config.addinivalue_line("filterwarnings", "ignore::aiohttp.web_exceptions.NotAppKeyWarning")


@pytest.fixture(autouse=True)
def fail_on_deprecation_report(caplog: pytest.LogCaptureFixture) -> Generator[None]:
    """Fail a test when Home Assistant logs a deprecation this integration caused."""
    yield
    reports = [
        message
        for record in [*caplog.get_records("setup"), *caplog.get_records("call")]
        if record.levelno >= logging.WARNING
        and DOMAIN in (message := record.getMessage())
        and message.startswith(("Detected that custom integration", "The deprecated"))
    ]
    assert not reports, "\n".join(reports)


@pytest.fixture
def source_states(hass: HomeAssistant) -> None:
    """Provide one source sensor per measurement."""
    for source, (value, unit) in SOURCE_STATES.items():
        hass.states.async_set(SOURCES[source], value, {ATTR_UNIT_OF_MEASUREMENT: unit})


@pytest.fixture
def config_entry(request: pytest.FixtureRequest) -> MockConfigEntry:
    """Return a config entry using every source; parametrize it indirectly to set its options."""
    return MockConfigEntry(
        domain=DOMAIN,
        title="Garden",
        data=SOURCES,
        options=getattr(request, "param", {}),
    )


@pytest.fixture
async def init_integration(
    hass: HomeAssistant,
    source_states: None,
    config_entry: MockConfigEntry,
) -> MockConfigEntry:
    """
    Set up the integration from a config entry.

    Returns:
        The config entry, now loaded.

    """
    config_entry.add_to_hass(hass)
    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    return config_entry
