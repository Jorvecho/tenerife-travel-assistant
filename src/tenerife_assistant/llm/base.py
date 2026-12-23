"""Interfaz común para los clientes de modelos de lenguaje."""

from __future__ import annotations

from typing import Protocol

from tenerife_assistant.domain.models import ChatMessage


class LLMError(RuntimeError):
    """El proveedor del modelo no ha podido devolver una respuesta."""


class LLMClient(Protocol):
    """Cliente capaz de generar texto a partir de un prompt."""

    def generate(
            self,
            prompt: str,
            instructions: str | None = None,
            history: tuple[ChatMessage, ...] = ()) -> str:
        """Genera una respuesta de texto.

        Args:
            prompt: entrada del usuario.
            instructions: instrucciones de sistema opcionales.
            history: mensajes previos de la conversación.

        Raises:
            LLMError: si la llamada al proveedor falla.
        """
        ...
