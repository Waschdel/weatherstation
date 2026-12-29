"""Options flow for weatherstation."""

from typing import Any

from homeassistant import config_entries

from .schemas import get_options_schema, get_units_schema


class WeatherstationOptionsFlow(config_entries.OptionsFlowWithReload):
    """Let the user tune the computed values after setup."""

    async def async_step_init(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> config_entries.ConfigFlowResult:
        """
        Show and process the options form.

        Returns:
            The form, or the stored options.

        """
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        units_schema = get_units_schema(self.hass, self.config_entry.data)
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                get_options_schema().extend(units_schema.schema),
                self.config_entry.options,
            ),
        )


__all__ = ["WeatherstationOptionsFlow"]
