"""Configuración del asistente: credenciales, modelos, rutas y recuperación."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

_DATA_DIR = Path(__file__).resolve().parents[2] / "data"


class MissingApiKeyError(RuntimeError):
    """No se ha encontrado la API key en el entorno ni en el fichero .env."""


@dataclass(frozen=True)
class GenerationSettings:
    """Parámetros de generación que se envían al modelo en cada llamada."""

    model: str = "gpt-4.1-mini"
    temperature: float = 0.2
    top_p: float = 1.0
    max_output_tokens: int = 500
    max_tool_rounds: int = 5


@dataclass(frozen=True)
class EmbeddingSettings:
    """Modelo que convierte los textos en vectores."""

    model: str = "text-embedding-3-small"


@dataclass(frozen=True)
class IngestionSettings:
    """Rutas y parámetros para convertir la guía en fragmentos."""

    guide_path: Path = _DATA_DIR / "raw" / "TENERIFE.pdf"
    chunks_path: Path = _DATA_DIR / "processed" / "chunks.jsonl"
    max_chunk_chars: int = 900


@dataclass(frozen=True)
class IndexSettings:
    """Carpeta en la que se guarda el índice vectorial."""

    path: Path = _DATA_DIR / "index"


@dataclass(frozen=True)
class RetrievalSettings:
    """Número de fragmentos que se recuperan para cada pregunta."""

    k: int = 4


@dataclass(frozen=True)
class ConversationSettings:
    """Número de tokens que se mantienen en la historia de la conversación."""

    max_history_tokens: int = 2000


@dataclass(frozen=True)
class Settings:
    """Configuración completa del asistente."""

    openai_api_key: str = field(repr=False)
    generation: GenerationSettings = field(default_factory=GenerationSettings)
    embedding: EmbeddingSettings = field(default_factory=EmbeddingSettings)
    ingestion: IngestionSettings = field(default_factory=IngestionSettings)
    index: IndexSettings = field(default_factory=IndexSettings)
    retrieval: RetrievalSettings = field(default_factory=RetrievalSettings)
    conversation: ConversationSettings = field(default_factory=ConversationSettings)


def load_settings() -> Settings:
    """Carga la configuración leyendo la API key del entorno o del fichero .env.

    Raises:
        MissingApiKeyError: si ``OPENAI_API_KEY`` no está definida o está vacía.
    """
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise MissingApiKeyError(
            "Falta OPENAI_API_KEY: copia .env.template como .env y rellénala."
        )
    return Settings(openai_api_key=api_key)
