"""Tests de get_weather sin llamadas reales a Open-Meteo."""

import json

import pytest
import requests

from tenerife_assistant.domain.models import WeatherForecast
from tenerife_assistant.tools.weather import (
    WeatherError,
    find_coordinates,
    get_weather,
)

VENEZUELA = {
    "name": "Puerto de La Cruz",
    "latitude": 10.21,
    "longitude": -64.63,
    "admin2": "Municipio Juan Antonio Sotillo",
}
TENERIFE = {
    "name": "Puerto de la Cruz",
    "latitude": 28.42,
    "longitude": -16.55,
    "admin2": "Provincia de Santa Cruz de Tenerife",
}
GEORGIA = {"name": "Anaga", "latitude": 41.67, "longitude": 44.1}

FORECAST = {
    "daily": {
        "time": ["2026-12-26"],
        "weather_code": [3],
        "temperature_2m_max": [22.0],
        "temperature_2m_min": [17.0],
        "precipitation_probability_max": [10],
        "wind_speed_10m_max": [30.6],
    }
}


def make_response(data, status=200):
    response = requests.Response()
    response.status_code = status
    response._content = json.dumps(data).encode()
    return response


class FakeOpenMeteo:
    """Sustituye a requests.get y guarda las llamadas que recibe."""

    def __init__(self):
        self.places = make_response({"results": [VENEZUELA, TENERIFE]})
        self.forecast = make_response(FORECAST)
        self.calls = []

    def get(self, url, params=None, timeout=None):
        self.calls.append({"url": url, "params": params, "timeout": timeout})
        return self.places if "geocoding" in url else self.forecast


@pytest.fixture
def api(monkeypatch):
    fake = FakeOpenMeteo()
    monkeypatch.setattr(requests, "get", fake.get)
    return fake


def test_find_coordinates_chooses_the_place_in_tenerife(api):
    assert find_coordinates("Puerto de la Cruz") == (28.42, -16.55)


def test_find_coordinates_fails_if_the_place_does_not_exist(api):
    api.places = make_response({"generationtime_ms": 0.5})

    with pytest.raises(WeatherError):
        find_coordinates("Teide")


def test_find_coordinates_fails_if_the_place_is_not_in_tenerife(api):
    api.places = make_response({"results": [GEORGIA]})

    with pytest.raises(WeatherError):
        find_coordinates("Anaga")


def test_get_weather_returns_the_forecast(api):
    assert get_weather("Puerto de la Cruz", "2026-12-26") == WeatherForecast(
        place="Puerto de la Cruz",
        date="2026-12-26",
        description="nublado",
        max_temperature=22.0,
        min_temperature=17.0,
        rain_probability=10,
        max_wind=30.6,
    )


def test_get_weather_asks_for_that_place_and_day(api):
    get_weather("Puerto de la Cruz", "2026-12-26")

    params = api.calls[-1]["params"]
    assert (params["latitude"], params["longitude"]) == (28.42, -16.55)
    assert params["start_date"] == params["end_date"] == "2026-12-26"


def test_get_weather_fails_if_the_date_is_not_valid(api):
    error = {"error": True, "reason": "'start_date' is out of allowed range"}
    api.forecast = make_response(error, status=400)

    with pytest.raises(WeatherError):
        get_weather("Puerto de la Cruz", "2027-03-01")


def test_get_weather_fails_if_there_is_no_connection(monkeypatch):
    def no_connection(*args, **kwargs):
        raise requests.ConnectionError("sin conexión")

    monkeypatch.setattr(requests, "get", no_connection)

    with pytest.raises(WeatherError):
        get_weather("Puerto de la Cruz", "2026-12-26")


def test_all_the_calls_have_a_timeout(api):
    get_weather("Puerto de la Cruz", "2026-12-26")

    assert all(call["timeout"] for call in api.calls)
