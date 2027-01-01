"""The dashboard card is served, loaded by the frontend and fits the sensors it shows."""

from http import HTTPStatus
import re

import pytest
from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.weatherstation.const import CONF_PRESSURE_CHANGE_HOURS
from custom_components.weatherstation.sensor import ENTITY_DESCRIPTIONS
from custom_components.weatherstation.utils.card import CARD_DIRECTORY, CARD_FILE
from homeassistant.components.frontend import DATA_EXTRA_MODULE_URL
from homeassistant.components.sensor import DEVICE_CLASS_UNITS, SensorDeviceClass
from homeassistant.const import UnitOfPressure, UnitOfVolumetricFlux
from homeassistant.core import HomeAssistant
from homeassistant.util.unit_conversion import BaseUnitConverter, PressureConverter, SpeedConverter

# The card shows these another way: the direction by name, and single days and the week instead of the total.
NOT_SHOWN = {"wind_direction_name", "precipitation"}


@pytest.mark.usefixtures("init_integration")
async def test_card_and_its_imports_are_served(hass: HomeAssistant, hass_client: ClientSessionGenerator) -> None:
    """The frontend loads the card without a resource being added, and every file it imports exists."""
    (url,) = [url for url in hass.data[DATA_EXTRA_MODULE_URL].urls if CARD_FILE in url]
    client = await hass_client()

    response = await client.get(url)
    assert response.status == HTTPStatus.OK
    imports = re.findall(r'from "\./([^"]+)"', await response.text())
    assert imports
    for name in imports:
        assert (await client.get(url.replace(CARD_FILE, name))).status == HTTPStatus.OK


async def test_card_knows_every_sensor(hass: HomeAssistant) -> None:
    """A renamed or added sensor key is noticed here instead of as a missing value on the dashboard."""
    source = await hass.async_add_executor_job((CARD_DIRECTORY / CARD_FILE).read_text, "utf-8")
    computed = re.search(r"COMPUTED_VALUES = \[(.*?)\]", source, re.DOTALL)
    measured = re.search(r"MEASURED_VALUES = \{(.*?)\}", source, re.DOTALL)
    assert computed is not None
    assert measured is not None

    described = {
        description.key: description for description in ENTITY_DESCRIPTIONS if description.key not in NOT_SHOWN
    }
    assert set(re.findall(r'"(\w+)"', computed[1])) == {
        description.translation_key for description in described.values() if description.translation_key
    }
    assert dict(re.findall(r'(\w+): "(\w+)"', measured[1])) == {
        description.device_class: key for key, description in described.items() if not description.translation_key
    }


@pytest.mark.parametrize("config_entry", [{}, {CONF_PRESSURE_CHANGE_HOURS: 6}], indirect=True)
async def test_pressure_change_tells_its_period(hass: HomeAssistant, init_integration: MockConfigEntry) -> None:
    """The card names the period the change was computed over, which is an option."""
    state = hass.states.get("sensor.garden_air_pressure_change")
    assert state is not None
    assert state.attributes["period_hours"] == init_integration.options.get(CONF_PRESSURE_CHANGE_HOURS, 3)


@pytest.mark.parametrize(
    ("table", "converter", "target"),
    [
        ("HPA_PER_UNIT", PressureConverter, UnitOfPressure.HPA),
        ("MM_PER_HOUR_PER_UNIT", SpeedConverter, UnitOfVolumetricFlux.MILLIMETERS_PER_HOUR),
    ],
)
async def test_card_converts_every_unit(
    hass: HomeAssistant, table: str, converter: type[BaseUnitConverter], target: str
) -> None:
    """Each unit Home Assistant offers for the entity has the right factor in the card."""
    source = await hass.async_add_executor_job((CARD_DIRECTORY / CARD_FILE).read_text, "utf-8")
    block = re.search(rf"const {table} = \{{(.*?)\}};", source, re.DOTALL)
    assert block is not None
    factors = {
        unit: float(value) / float(divisor or 1)
        for unit, value, divisor in re.findall(r'"?([\w₂/]+)"?: ([\d.]+)(?: / (\d+))?', block[1])
    }
    device_class = (
        SensorDeviceClass.ATMOSPHERIC_PRESSURE
        if converter is PressureConverter
        else SensorDeviceClass.PRECIPITATION_INTENSITY
    )

    assert factors == {
        str(unit): pytest.approx(converter.convert(1, unit, target), rel=1e-5)
        for unit in DEVICE_CLASS_UNITS[device_class]
    }
