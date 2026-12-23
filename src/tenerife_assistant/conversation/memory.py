"""Memoria de una conversación."""

from __future__ import annotations

from tenerife_assistant.conversation.tokens import TokenCounter
from tenerife_assistant.domain.models import ChatMessage


class ConversationMemory:
    """Guarda los mensajes de una conversación en el orden en que ocurren."""

    def __init__(self, token_counter: TokenCounter, max_tokens: int) -> None:
        self._messages: list[ChatMessage] = []
        self._token_counter = token_counter
        self._max_tokens = max_tokens

    @property
    def messages(self) -> tuple[ChatMessage, ...]:
        """Mensajes guardados, del más antiguo al más reciente."""
        return tuple(self._messages)

    def add_turn(self, question: str, answer: str) -> None:
        """Guarda la pregunta del turista y la respuesta del asistente."""
        self._messages.append(ChatMessage(role="user", content=question))
        self._messages.append(ChatMessage(role="assistant", content=answer))

        total_tokens = self._calculate_total_tokens()

        while total_tokens > self._max_tokens and len(self._messages) > 2:
            self._messages = self._messages[2:]
            total_tokens = self._calculate_total_tokens()

    def _calculate_total_tokens(self) -> int:
        """Calcula el número total de tokens en los mensajes guardados."""
        return sum(
            self._token_counter.count_tokens(message.content)
            for message in self._messages
        )
