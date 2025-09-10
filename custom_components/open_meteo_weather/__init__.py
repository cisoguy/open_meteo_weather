from __future__ import annotations
import logging
from datetime import timedelta
from typing import Any

import async_timeout
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .const import (
    DOMAIN,
    DEFAULT_UPDATE_MINUTES,
    CONF_FORECAST_MODE,
    CONF_LAT,
    CONF_LON,
    CONF_USE_SYSTEM_COORDS,
)

_LOGGER = logging.getLogger(__name__)

PLATFORMS = ["weather"]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Open Meteo Weather from a config entry."""
    hass.data.setdefault(DOMAIN, {})

    update_minutes = entry.options.get("update_minutes", DEFAULT_UPDATE_MINUTES)
    use_system_coords = entry.data.get(CONF_USE_SYSTEM_COORDS, True)

    if use_system_coords:
        lat = hass.config.latitude
        lon = hass.config.longitude
    else:
        lat = entry.data.get(CONF_LAT)
        lon = entry.data.get(CONF_LON)

    forecast_mode = entry.options.get(CONF_FORECAST_MODE, entry.data.get(CONF_FORECAST_MODE, "both"))

    session = async_get_clientsession(hass)

    async def _async_update_data() -> dict[str, Any]:
        """Fetch data from Open-Meteo."""
        base = "https://api.open-meteo.com/v1/forecast"
        current_vars = ",".join([
            "temperature_2m",
            "relative_humidity_2m",
            "apparent_temperature",
            "precipitation",
            "weather_code",
            "wind_speed_10m",
            "wind_direction_10m"
        ])
        hourly_vars = ",".join([
            "temperature_2m",
            "precipitation",
            "weather_code",
            "wind_speed_10m",
            "wind_direction_10m"
        ])
        daily_vars = ",".join([
            "weather_code",
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_sum",
            "wind_speed_10m_max",
            "wind_direction_10m_dominant"
        ])

        params = {
            "latitude": lat,
            "longitude": lon,
            "timezone": "auto",
            "current": current_vars
        }
        if forecast_mode in ("hourly", "both"):
            params["hourly"] = hourly_vars
            params["forecast_days"] = 7
        if forecast_mode in ("daily", "both"):
            params["daily"] = daily_vars
            params["forecast_days"] = 10

        # Build URL manually to avoid extra deps
        from yarl import URL
        url = URL(base).with_query(params)

        async with async_timeout.timeout(30):
            async with session.get(url) as resp:
                resp.raise_for_status()
                data = await resp.json()

        data["_coords"] = {"lat": lat, "lon": lon}
        data["_forecast_mode"] = forecast_mode
        return data

    coordinator = DataUpdateCoordinator(
        hass,
        _LOGGER,
        name=f"Open Meteo ({lat},{lon})",
        update_method=_async_update_data,
        update_interval=timedelta(minutes=update_minutes),
    )

    await coordinator.async_config_entry_first_refresh()

    hass.data[DOMAIN][entry.entry_id] = {
        "coordinator": coordinator,
        "lat": lat,
        "lon": lon,
        "forecast_mode": forecast_mode,
    }

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unload_ok
