# Open Meteo Weather (Custom Integration for Home Assistant)

Полностью открытая интеграция погоды на базе [Open‑Meteo](https://open-meteo.com/) без ключей API. Поддерживает текущие условия, почасовой и суточный прогнозы, `config_flow`, `DataUpdateCoordinator`, сущность `weather`.

## Возможности
- Источник данных: Open‑Meteo (без регистрации и ключей).
- Сущность `weather.*` с текущими параметрами, почасовым и суточным прогнозами.
- Настройки в UI: интервал обновления, режим прогноза, координаты (системные/ручные).
- Полностью открытый код, HACS-совместимость.

## Установка через HACS (кастомный репозиторий)
1. Откройте **HACS → Integrations → ⋮ → Custom repositories**.
2. Укажите URL вашего форка этого репозитория и **Category: Integration**.
3. Добавьте и установите **Open Meteo Weather**.
4. Перезапустите Home Assistant.
5. Настройте: **Settings → Devices & Services → Add Integration → Open Meteo Weather**.

## Ручная установка
Скопируйте папку `custom_components/open_meteo_weather` в `<config>/custom_components/` и перезапустите Home Assistant.

## Опции
- `update_minutes`: интервал обновления (3–120 минут, по умолчанию 10).
- `forecast_mode`: `hourly` | `daily` | `both`.

## Пример карточки Lovelace
```yaml
type: weather-forecast
entity: weather.open_meteo_weather
name: Погода (Open Meteo)
show_current: true
show_forecast: true
```

## Лицензия
MIT
