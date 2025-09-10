from __future__ import annotations

from typing import Any
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResult

from .const import (
    DOMAIN,
    DEFAULT_NAME,
    CONF_USE_SYSTEM_COORDS,
    CONF_LAT,
    CONF_LON,
    CONF_FORECAST_MODE,
    FORECAST_BOTH,
    FORECAST_DAILY,
    FORECAST_HOURLY,
    DEFAULT_UPDATE_MINUTES,
)

STEP_USER_SCHEMA = vol.Schema(
    {
        vol.Required("name", default=DEFAULT_NAME): str,
        vol.Required(CONF_USE_SYSTEM_COORDS, default=True): bool,
        vol.Optional(CONF_LAT): vol.Coerce(float),
        vol.Optional(CONF_LON): vol.Coerce(float),
        vol.Required(CONF_FORECAST_MODE, default=FORECAST_BOTH): vol.In(
            [FORECAST_HOURLY, FORECAST_DAILY, FORECAST_BOTH]
        ),
    }
)

STEP_OPTIONS_SCHEMA = vol.Schema(
    {
        vol.Required("update_minutes", default=DEFAULT_UPDATE_MINUTES): vol.All(
            vol.Coerce(int), vol.Range(min=3, max=120)
        ),
        vol.Required(CONF_FORECAST_MODE, default=FORECAST_BOTH): vol.In(
            [FORECAST_HOURLY, FORECAST_DAILY, FORECAST_BOTH]
        ),
    }
)

class OpenMeteoConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        if user_input is None:
            return self.async_show_form(step_id="user", data_schema=STEP_USER_SCHEMA)

        if not user_input.get(CONF_USE_SYSTEM_COORDS, True):
            # check coords provided
            if user_input.get(CONF_LAT) is None or user_input.get(CONF_LON) is None:
                return self.async_show_form(
                    step_id="user",
                    data_schema=STEP_USER_SCHEMA,
                    errors={"base": "coords_required"},
                )

        title = user_input.get("name", DEFAULT_NAME)
        return self.async_create_entry(title=title, data=user_input)

    async def async_step_import(self, user_input: dict[str, Any]) -> FlowResult:
        # YAML import not used, but we keep the method for completeness
        return await self.async_step_user(user_input)

    async def async_step_options(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        return self.async_show_form(step_id="options", data_schema=STEP_OPTIONS_SCHEMA)

    async def async_get_options_flow(self, config_entry):
        return OpenMeteoOptionsFlow(config_entry)


class OpenMeteoOptionsFlow(config_entries.OptionsFlow):
    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        self.config_entry = config_entry

    async def async_step_init(self, user_input=None):
        return await self.async_step_options()

    async def async_step_options(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        return self.async_show_form(step_id="options", data_schema=STEP_OPTIONS_SCHEMA)
