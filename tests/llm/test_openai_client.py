"""Tests de OpenAIClient sin llamadas reales a la API."""

from types import SimpleNamespace

import pytest

from tenerife_assistant.config import GenerationSettings
from tenerife_assistant.domain.models import ChatMessage, WeatherForecast
from tenerife_assistant.llm.base import LLMError
from tenerife_assistant.llm.openai_client import OpenAIClient
from tenerife_assistant.tools.executor import ToolExecutor, ToolSpec

SCHEMA = {"type": "function", "name": "get_weather"}


def text_response(text):
    return SimpleNamespace(output=[], output_text=text)


def tool_response(*call_ids):
    """Respuesta en la que el modelo pide el tiempo una vez por cada call_id."""
    output = [
        SimpleNamespace(
            type="function_call",
            name="get_weather",
            arguments='{"place": "Los Cristianos", "date": "2026-12-26"}',
            call_id=call_id,
        )
        for call_id in call_ids
    ]
    return SimpleNamespace(output=output, output_text="")


class FakeResponses:
    """Sustituye a la API: guarda las llamadas y devuelve respuestas preparadas."""

    def __init__(self):
        self.calls = []
        self.prepared = [text_response("Respuesta")]

    def create(self, **kwargs):
        self.calls.append({**kwargs, "input": list(kwargs["input"])})
        # La última respuesta se repite si se piden más
        return self.prepared.pop(0) if len(self.prepared) > 1 else self.prepared[0]


@pytest.fixture
def api():
    return FakeResponses()


@pytest.fixture
def client(api, monkeypatch):
    client = OpenAIClient("clave-falsa", GenerationSettings())
    monkeypatch.setattr(client._client.responses, "create", api.create)
    return client


@pytest.fixture
def tools():
    def fake_weather(place, date):
        return WeatherForecast(place, date, "nublado", 22.0, 17.0, 10, 30.6)

    return ToolExecutor([ToolSpec(SCHEMA, fake_weather)])


def test_generate_without_history_sends_only_the_prompt(client, api):
    assert client.generate("¿Qué ver?") == "Respuesta"
    assert api.calls[0]["input"] == [{"role": "user", "content": "¿Qué ver?"}]


def test_generate_sends_the_history_before_the_prompt(client, api):
    history = (ChatMessage("user", "Hola"), ChatMessage("assistant", "¡Hola!"))

    client.generate("¿Qué ver?", history=history)

    assert api.calls[0]["input"] == [
        {"role": "user", "content": "Hola"},
        {"role": "assistant", "content": "¡Hola!"},
        {"role": "user", "content": "¿Qué ver?"},
    ]


def test_generate_sends_the_schemas(client, api, tools):
    client.generate("¿Qué ver?", tools=tools)

    assert api.calls[0]["tools"] == [SCHEMA]


def test_generate_calls_the_model_once_if_it_does_not_ask_for_tools(client, api, tools):
    assert client.generate("¿Qué ver?", tools=tools) == "Respuesta"
    assert len(api.calls) == 1


def test_generate_gives_the_tool_result_to_the_model(client, api, tools):
    request = tool_response("call_1")
    api.prepared = [request, text_response("Estará nublado")]

    assert client.generate("¿Lloverá?", tools=tools) == "Estará nublado"

    question, call, result = api.calls[1]["input"]
    assert question == {"role": "user", "content": "¿Lloverá?"}
    assert call is request.output[0]
    assert result["type"] == "function_call_output"
    assert result["call_id"] == "call_1"
    assert "nublado" in result["output"]


def test_generate_answers_every_call_of_the_same_round(client, api, tools):
    api.prepared = [tool_response("call_1", "call_2"), text_response("Listo")]

    client.generate("¿Lloverá?", tools=tools)

    results = api.calls[1]["input"][-2:]
    assert [result["call_id"] for result in results] == ["call_1", "call_2"]


def test_generate_fails_if_the_model_never_stops_asking_for_tools(client, api, tools):
    api.prepared = [tool_response("call_1")]

    with pytest.raises(LLMError):
        client.generate("¿Lloverá?", tools=tools)

    assert len(api.calls) == GenerationSettings().max_tool_rounds
