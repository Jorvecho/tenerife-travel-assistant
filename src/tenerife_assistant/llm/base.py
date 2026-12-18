"""Interfaz común para los clientes de modelos de lenguaje."""

from __future__ import annotations

from typing import Protocol


class LLMError(RuntimeError):
    """El proveedor del modelo no ha podido devolver una respuesta."""


class LLMClient(Protocol):
    """Cliente capaz de generar texto a partir de un prompt."""

    def generate(self, prompt: str, instructions: str | None = None) -> str:
        """Genera una respuesta de texto.

        Args:
            prompt: entrada del usuario.
            instructions: instrucciones de sistema opcionales.

        Raises:
            LLMError: si la llamada al proveedor falla.
        """
        ...
