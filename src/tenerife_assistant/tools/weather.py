"""Consulta la predicción del tiempo en Open-Meteo."""

from __future__ import annotations

import requests

from tenerife_assistant.domain.models import WeatherForecast
from tenerife_assistant.tools.weather_codes import WEATHER_CODES

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
PROVINCE = "Provincia de Santa Cruz de Tenerife"
TIMEOUT_SECONDS = 10
DAILY_FIELDS = (
    "weather_code,temperature_2m_max,temperature_2m_min,"
    "precipitation_probability_max,wind_speed_10m_max"
)
WEATHER_SCHEMA = {
    "type": "function",
    "name": "get_weather",
    "description": (
        "Consulta el tiempo para una ciudad o ubicación "
        "en un día en particular de Tenerife. "
        "Úsala cuando el usuario pregunte por meteorología."
    ),
    "strict": True,
    "parameters": {
        "type": "object",
        "properties": {
            "place": {
                "type": "string",
                "description": (
                    "Pueblo o ciudad de Tenerife, "
                    "por ejemplo Los Cristianos o La Orotava. "
                    "Si preguntan por una zona o por el Teide, "
                    "usa un pueblo de esa zona."
                ),
            },
            "date": {
                "type": "string",
                "description": (
                    "La fecha para la que obtener "
                    "la predicción del tiempo (AAAA-MM-DD)."
                ),
            },
        },
        "required": ["place", "date"],
        "additionalProperties": False,
    },
}


class WeatherError(RuntimeError):
    """No se ha podido obtener la predicción del tiempo."""


def find_coordinates(place: str) -> tuple[float, float]:
    """Devuelve la latitud y la longitud de un lugar de Tenerife.

    Raises:
        WeatherError: si no encuentra el lugar o falla la conexión.
    """
    try:
        response = requests.get(
            GEOCODING_URL,
            params={"name": place, "count": 10, "language": "es", "format": "json"},
            timeout=TIMEOUT_SECONDS,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise WeatherError(f"No se pudo obtener las coordenadas de {place}") from exc

    payload = response.json()
    results = payload.get("results") or []

    locations = [r for r in results if r.get("admin2") == PROVINCE]
    if not locations:
        raise WeatherError(f"No se encontraron coordenadas para: {place}")

    return locations[0]["latitude"], locations[0]["longitude"]


def get_weather(place: str, date: str) -> WeatherForecast:
    """Devuelve la predicción de un lugar para un día (AAAA-MM-DD).

    Raises:
        WeatherError: si no encuentra el lugar, la fecha no vale o falla la conexión.
    """
    latitude, longitude = find_coordinates(place)

    try:
        response = requests.get(
            FORECAST_URL,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "daily": DAILY_FIELDS,
                "start_date": date,
                "end_date": date,
                "timezone": "auto",
            },
            timeout=TIMEOUT_SECONDS,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise WeatherError(
            f"No se pudo obtener la predicción de {place} para el {date}. "
            "Puede que falten más de 16 días o que falle el servicio."
        ) from exc

    daily = response.json()["daily"]
    return WeatherForecast(
        place=place,
        date=date,
        description=WEATHER_CODES[daily["weather_code"][0]],
        max_temperature=daily["temperature_2m_max"][0],
        min_temperature=daily["temperature_2m_min"][0],
        rain_probability=daily["precipitation_probability_max"][0],
        max_wind=daily["wind_speed_10m_max"][0],
    )
