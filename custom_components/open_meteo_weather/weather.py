from __future__ import annotations
from datetime import datetime
import logging
from typing import Any

from homeassistant.components.weather import (
    WeatherEntity,
    WeatherEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .const import DOMAIN, ATTRIBUTION, FORECAST_BOTH, FORECAST_DAILY, FORECAST_HOURLY

_LOGGER = logging.getLogger(__name__)

CONDITION_MAP = {
    # Open-Meteo weather codes to HA conditions
    0: "sunny",
    1: "partlycloudy",
    2: "partlycloudy",
    3: "cloudy",
    45: "fog",
    48: "fog",
    51: "rainy",
    53: "rainy",
    55: "rainy",
    56: "rainy",
    57: "rainy",
    61: "rainy",
    63: "rainy",
    65: "rainy",
    66: "hail",
    67: "hail",
    71: "snowy",
    73: "snowy",
    75: "snowy",
    77: "snowy",
    80: "rainy",
    81: "rainy",
    82: "rainy",
    85: "snowy",
    86: "snowy",
    95: "lightning",
    96: "lightning",
    99: "lightning",
}

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities):
    data = hass.data[DOMAIN][entry.entry_id]
    coordinator = data["coordinator"]

    name = entry.title or "Open Meteo"
    entity = OpenMeteoWeatherEntity(coordinator, name)
    async_add_entities([entity], update_before_add=True)


class OpenMeteoWeatherEntity(CoordinatorEntity, WeatherEntity):
    _attr_has_entity_name = True
    _attr_name = "Open Meteo Weather"
    _attr_extra_state_attributes = {"attribution": ATTRIBUTION}
    _attr_supported_features = (
        WeatherEntityFeature.FORECAST_DAILY | WeatherEntityFeature.FORECAST_HOURLY
    )

    def __init__(self, coordinator, name: str):
        super().__init__(coordinator)
        self._attr_unique_id = f"open_meteo_{coordinator.name}"
        self._attr_translation_key = "open_meteo_weather"
        self._name = name

    @property
    def name(self):
        return self._name

    @property
    def native_temperature(self):
        current = self.coordinator.data.get("current", {})
        return current.get("temperature_2m")

    @property
    def native_apparent_temperature(self):
        current = self.coordinator.data.get("current", {})
        return current.get("apparent_temperature")

    @property
    def humidity(self):
        current = self.coordinator.data.get("current", {})
        return current.get("relative_humidity_2m")

    @property
    def condition(self):
        current = self.coordinator.data.get("current", {})
        code = current.get("weather_code")
        return CONDITION_MAP.get(code, None)

    @property
    def native_wind_speed(self):
        current = self.coordinator.data.get("current", {})
        return current.get("wind_speed_10m")

    @property
    def wind_bearing(self):
        current = self.coordinator.data.get("current", {})
        return current.get("wind_direction_10m")

    @property
    def native_precipitation(self):
        current = self.coordinator.data.get("current", {})
        return current.get("precipitation")

    @property
    def available(self) -> bool:
        return self.coordinator.data is not None

    def _parse_iso(self, s: str) -> datetime:
        return dt_util.parse_datetime(s) or dt_util.as_local(datetime.fromisoformat(s))

    async def async_get_forecast_daily(self):
        daily = self.coordinator.data.get("daily")
        if not daily:
            return []
        result = []
        for i, date_str in enumerate(daily.get("time", [])):
            fc = {
                "datetime": self._parse_iso(date_str),
                "condition": CONDITION_MAP.get(daily["weather_code"][i], None),
                "temperature": daily["temperature_2m_max"][i],
                "templow": daily["temperature_2m_min"][i],
                "precipitation": daily.get("precipitation_sum", [None]*len(daily["time"]))[i],
                "wind_speed": daily.get("wind_speed_10m_max", [None]*len(daily["time"]))[i],
                "wind_bearing": daily.get("wind_direction_10m_dominant", [None]*len(daily["time"]))[i],
            }
            result.append(fc)
        return result

    async def async_get_forecast_hourly(self):
        hourly = self.coordinator.data.get("hourly")
        if not hourly:
            return []
        result = []
        for i, time_str in enumerate(hourly.get("time", [])):
            fc = {
                "datetime": self._parse_iso(time_str),
                "condition": CONDITION_MAP.get(hourly["weather_code"][i], None),
                "temperature": hourly["temperature_2m"][i],
                "precipitation": hourly.get("precipitation", [None]*len(hourly["time"]))[i],
                "wind_speed": hourly.get("wind_speed_10m", [None]*len(hourly["time"]))[i],
                "wind_bearing": hourly.get("wind_direction_10m", [None]*len(hourly["time"]))[i],
            }
            result.append(fc)
        return result
