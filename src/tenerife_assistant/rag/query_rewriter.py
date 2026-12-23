"""Reescritura de la pregunta para mejorar la búsqueda."""

from __future__ import annotations

from tenerife_assistant.domain.models import ChatMessage
from tenerife_assistant.llm.base import LLMClient
from tenerife_assistant.rag.prompts import REWRITE_INSTRUCTIONS


class QueryRewriter:
    """Reescribe las preguntas del usuario para que funcionen mejor."""

    def __init__(self, llm: LLMClient) -> None:
        self._llm = llm

    def rewrite(self, question: str, history: tuple[ChatMessage, ...] = ()) -> str:
        """Reescribe las preguntas del usuario para que funcionen mejor."""
        return (
            self._llm.generate(
                prompt=question, instructions=REWRITE_INSTRUCTIONS, history=history
            ).strip()
            or question
        )
