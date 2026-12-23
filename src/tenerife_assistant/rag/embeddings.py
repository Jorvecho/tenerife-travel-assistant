"""Conversión de textos en embeddings."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from openai import OpenAI, OpenAIError

from tenerife_assistant.config import EmbeddingSettings


class EmbeddingError(RuntimeError):
    """El proveedor no ha podido calcular los embeddings."""


class EmbeddingProvider(Protocol):
    """Componente capaz de convertir textos en vectores."""

    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        """Devuelve un vector por texto, en el mismo orden.

        Raises:
            EmbeddingError: si la llamada al proveedor falla.
        """
        ...


class OpenAIEmbeddings:
    """Implementación de ``EmbeddingProvider`` con los modelos de OpenAI."""

    def __init__(self, api_key: str, settings: EmbeddingSettings) -> None:
        self._client = OpenAI(api_key=api_key)
        self._settings = settings

    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        """Calcula los embeddings de todos los textos en una sola llamada.

        Raises:
            ValueError: si no hay textos o alguno está vacío.
            EmbeddingError: si la llamada a OpenAI falla.
        """
        if not texts or any(not text.strip() for text in texts):
            raise ValueError(
                "Se necesita al menos un texto y ninguno puede estar vacío."
            )

        try:
            response = self._client.embeddings.create(
                model=self._settings.model,
                input=list(texts),
            )
        except OpenAIError as exc:
            raise EmbeddingError(
                f"No se pudieron calcular los embeddings: {exc}"
            ) from exc

        return [item.embedding for item in response.data]
