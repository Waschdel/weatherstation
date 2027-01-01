"""Config flow for weatherstation — user setup and reconfigure."""

from collections.abc import Mapping
from typing import Any

from custom_components.weatherstation.const import CONF_DRY_AFTER_MINUTES, CONF_PRESSURE_CHANGE_HOURS, DOMAIN
from custom_components.weatherstation.logic import Source
from homeassistant import config_entries
from homeassistant.const import CONF_NAME
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er

from .options_flow import WeatherstationOptionsFlow
from .schemas import get_sources_schema, get_units_schema, get_user_schema
from .validators import validate_sources


class WeatherstationConfigFlowHandler(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle the config flow for weatherstation."""

    VERSION = 1

    def __init__(self) -> None:
        """Set up a flow that has not collected anything yet."""
        self._name = ""
        self._sources: dict[str, str] = {}
        self._options: dict[str, Any] = {}

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> WeatherstationOptionsFlow:
        """
        Return the options flow for this handler.

        Returns:
            The options flow instance.

        """
        return WeatherstationOptionsFlow()

    async def async_step_user(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> config_entries.ConfigFlowResult:
        """
        Handle a flow started by the user.

        Returns:
            The form, or the created config entry.

        """
        errors: dict[str, str] = {}

        if user_input is not None:
            sources = _selected_sources(user_input)
            errors = validate_sources(self.hass, sources)
            if not errors:
                if self._is_configured(sources):
                    return self.async_abort(reason="already_configured")
                self._name = user_input[CONF_NAME]
                self._sources = sources
                self._options = _without_units(user_input)
                return await self.async_step_units()

        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(get_user_schema(), user_input),
            errors=errors,
        )

    async def async_step_reconfigure(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> config_entries.ConfigFlowResult:
        """
        Let the user select other source sensors for an existing station.

        Returns:
            The form, or the abort that follows the entry update.

        """
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}

        if user_input is not None:
            sources = _selected_sources(user_input)
            errors = validate_sources(self.hass, sources)
            if not errors:
                if self._is_configured(sources, ignore_entry_id=entry.entry_id):
                    return self.async_abort(reason="already_configured")
                self._sources = sources
                self._options = _without_units(entry.options)
                return await self.async_step_units()

        own_entities = er.async_entries_for_config_entry(er.async_get(self.hass), entry.entry_id)
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(
                get_sources_schema(exclude=[entity.entity_id for entity in own_entities]),
                entry.data if user_input is None else user_input,
            ),
            errors=errors,
            description_placeholders={"name": entry.title},
        )

    async def async_step_units(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> config_entries.ConfigFlowResult:
        """
        Let the user select the units of the station, then finish the setup or reconfiguration.

        Returns:
            The form, the created config entry, or the abort that follows the entry update.

        """
        schema = get_units_schema(self.hass, self._sources)
        reconfigure = self.source == config_entries.SOURCE_RECONFIGURE

        if user_input is None and schema.schema:
            current = self._get_reconfigure_entry().options if reconfigure else {}
            return self.async_show_form(
                step_id="units",
                data_schema=self.add_suggested_values_to_schema(schema, current),
            )

        options = {**self._options, **(user_input or {})}
        if reconfigure:
            return self.async_update_reload_and_abort(
                self._get_reconfigure_entry(), data=self._sources, options=options
            )
        return self.async_create_entry(title=self._name, data=self._sources, options=options)

    def _is_configured(self, sources: Mapping[str, str], ignore_entry_id: str | None = None) -> bool:
        """
        Look for a station built from exactly the same sensors.

        Returns:
            True when another entry already combines them.

        """
        return any(
            entry.data == sources for entry in self._async_current_entries() if entry.entry_id != ignore_entry_id
        )


def _selected_sources(user_input: Mapping[str, Any]) -> dict[str, str]:
    return {source.value: user_input[source] for source in Source if user_input.get(source)}


def _without_units(values: Mapping[str, Any]) -> dict[str, Any]:
    return {key: values[key] for key in (CONF_PRESSURE_CHANGE_HOURS, CONF_DRY_AFTER_MINUTES) if key in values}


__all__ = ["WeatherstationConfigFlowHandler"]
