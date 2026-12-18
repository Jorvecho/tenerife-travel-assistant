"""Configuración del asistente: credenciales y parámetros del modelo."""

from __future__ import annotations

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv


class MissingApiKeyError(RuntimeError):
    """No se ha encontrado la API key en el entorno ni en el fichero .env."""


@dataclass(frozen=True)
class GenerationSettings:
    """Parámetros de generación que se envían al modelo en cada llamada."""

    model: str = "gpt-4.1-mini"
    temperature: float = 0.2
    top_p: float = 1.0
    max_output_tokens: int = 500


@dataclass(frozen=True)
class Settings:
    """Configuración completa del asistente."""

    openai_api_key: str = field(repr=False)
    generation: GenerationSettings = field(default_factory=GenerationSettings)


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
