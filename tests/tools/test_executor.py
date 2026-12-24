"""Tests de ToolExecutor con una herramienta de mentira."""

import json
import logging

import pytest

from tenerife_assistant.domain.models import WeatherForecast
from tenerife_assistant.tools.executor import ToolExecutor, ToolSpec

ARGUMENTS = '{"place": "Los Cristianos", "date": "2026-12-26"}'


def fake_weather(place, date):
    if place == "Teide":
        raise RuntimeError("No encuentro Teide")
    return WeatherForecast(place, date, "nublado", 22.0, 17.0, 10, 30.6)


@pytest.fixture
def executor():
    return ToolExecutor([ToolSpec({"name": "get_weather"}, fake_weather)])


def test_execute_returns_the_result(executor):
    result = json.loads(executor.execute("get_weather", ARGUMENTS))

    assert result["ok"] is True
    assert result["data"]["place"] == "Los Cristianos"
    assert result["data"]["max_temperature"] == 22.0


def test_execute_returns_the_error_if_the_function_fails(executor):
    arguments = '{"place": "Teide", "date": "2026-12-26"}'

    result = json.loads(executor.execute("get_weather", arguments))

    assert result == {"ok": False, "error": "No encuentro Teide"}


@pytest.mark.parametrize(
    ("name", "arguments"),
    [
        ("otra_herramienta", ARGUMENTS),
        ("get_weather", "esto no es JSON"),
        ("get_weather", '{"place": "Los Cristianos"}'),
    ],
    ids=["no existe", "JSON roto", "falta un dato"],
)
def test_execute_does_not_break_with_a_wrong_call(executor, name, arguments):
    result = json.loads(executor.execute(name, arguments))

    assert result["ok"] is False
    assert result["error"]


def test_execute_logs_a_correct_call(executor, caplog):
    with caplog.at_level(logging.INFO):
        executor.execute("get_weather", ARGUMENTS)

    assert "get_weather" in caplog.text
    assert "Los Cristianos" in caplog.text


def test_execute_logs_a_failed_call_as_a_warning(executor, caplog):
    executor.execute("get_weather", '{"place": "Teide", "date": "2026-12-26"}')

    assert caplog.records[-1].levelno >= logging.WARNING
    assert "No encuentro Teide" in caplog.text
