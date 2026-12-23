"""Memoria de una conversación."""

from __future__ import annotations

from tenerife_assistant.domain.models import ChatMessage


class ConversationMemory:
    """Guarda los mensajes de una conversación en el orden en que ocurren."""

    def __init__(self) -> None:
        self._messages: list[ChatMessage] = []

    @property
    def messages(self) -> tuple[ChatMessage, ...]:
        """Mensajes guardados, del más antiguo al más reciente."""
        return tuple(self._messages)

    def add_turn(self, question: str, answer: str) -> None:
        """Guarda la pregunta del turista y la respuesta del asistente."""
        self._messages.append(ChatMessage(role="user", content=question))
        self._messages.append(ChatMessage(role="assistant", content=answer))
