"""Tests de OpenAIEmbeddings sin llamadas reales a la API."""

from types import SimpleNamespace

import pytest
from openai import OpenAIError

from tenerife_assistant.config import EmbeddingSettings
from tenerife_assistant.rag.embeddings import EmbeddingError, OpenAIEmbeddings


@pytest.fixture
def embeddings() -> OpenAIEmbeddings:
    return OpenAIEmbeddings("clave-falsa", EmbeddingSettings(model="modelo-prueba"))


def test_returns_one_vector_per_text_in_order(embeddings, monkeypatch):
    calls = []

    def fake_create(**kwargs):
        calls.append(kwargs)
        data = [SimpleNamespace(embedding=[float(len(t))]) for t in kwargs["input"]]
        return SimpleNamespace(data=data)

    monkeypatch.setattr(embeddings._client.embeddings, "create", fake_create)

    assert embeddings.embed(["Teide", "La Laguna"]) == [[5.0], [9.0]]
    assert calls == [{"model": "modelo-prueba", "input": ["Teide", "La Laguna"]}]


@pytest.mark.parametrize("texts", [[], [""], ["Teide", "  "]])
def test_rejects_empty_texts(embeddings, texts):
    with pytest.raises(ValueError):
        embeddings.embed(texts)


def test_wraps_provider_errors(embeddings, monkeypatch):
    def failing_create(**kwargs):
        raise OpenAIError("sin conexión")

    monkeypatch.setattr(embeddings._client.embeddings, "create", failing_create)

    with pytest.raises(EmbeddingError):
        embeddings.embed(["Teide"])
