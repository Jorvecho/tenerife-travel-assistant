"""Tests de OpenAIClient sin llamadas reales a la API."""

from types import SimpleNamespace

import pytest

from tenerife_assistant.config import GenerationSettings
from tenerife_assistant.domain.models import ChatMessage
from tenerife_assistant.llm.openai_client import OpenAIClient


@pytest.fixture
def calls():
    return []


@pytest.fixture
def client(calls, monkeypatch):
    client = OpenAIClient("clave-falsa", GenerationSettings())

    def fake_create(**kwargs):
        calls.append(kwargs)
        return SimpleNamespace(output_text="Respuesta")

    monkeypatch.setattr(client._client.responses, "create", fake_create)
    return client


def test_generate_without_history_sends_only_the_prompt(client, calls):
    assert client.generate("¿Qué ver?") == "Respuesta"
    assert calls[0]["input"] == [{"role": "user", "content": "¿Qué ver?"}]


def test_generate_sends_the_history_before_the_prompt(client, calls):
    history = (ChatMessage("user", "Hola"), ChatMessage("assistant", "¡Hola!"))

    client.generate("¿Qué ver?", history=history)

    assert calls[0]["input"] == [
        {"role": "user", "content": "Hola"},
        {"role": "assistant", "content": "¡Hola!"},
        {"role": "user", "content": "¿Qué ver?"},
    ]
