"""Evaluación de la recuperación: comprueba si aparece el lugar esperado."""

from __future__ import annotations

import json
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from tenerife_assistant.domain.models import RetrievedChunk
from tenerife_assistant.rag.retriever import Retriever


@dataclass(frozen=True)
class RetrievalQuestion:
    """Pregunta de evaluación.

    Attributes:
        question: pregunta tal y como la haría un turista.
        places: lugares válidos como respuesta; vacío si la guía no la contesta.
    """

    question: str
    places: tuple[str, ...]


@dataclass(frozen=True)
class RetrievalResult:
    """Fragmentos recuperados para una pregunta, del más al menos parecido."""

    question: RetrievalQuestion
    retrieved: tuple[RetrievedChunk, ...]

    @property
    def rank(self) -> int | None:
        """Posición del primer acierto, empezando en 1, o ``None`` si no aparece."""
        for position, result in enumerate(self.retrieved, start=1):
            if result.chunk.place in self.question.places:
                return position
        return None


def load_questions(path: Path) -> list[RetrievalQuestion]:
    """Lee las preguntas de un fichero JSON."""
    items = json.loads(path.read_text(encoding="utf-8"))
    return [
        RetrievalQuestion(item["question"], tuple(item["places"])) for item in items
    ]


def evaluate(
    retriever: Retriever, questions: Sequence[RetrievalQuestion], k: int
) -> list[RetrievalResult]:
    """Recupera ``k`` fragmentos para cada pregunta."""
    return [
        RetrievalResult(question, tuple(retriever.retrieve(question.question, k)))
        for question in questions
    ]


def hit_rate(results: Sequence[RetrievalResult], k: int) -> float:
    """Proporción de preguntas con el lugar esperado entre los ``k`` primeros.

    Solo cuenta las preguntas que la guía contesta.

    Raises:
        ValueError: si ninguna pregunta tiene respuesta en la guía.
    """
    answerable = [result for result in results if result.question.places]
    if not answerable:
        raise ValueError("No hay preguntas con respuesta en la guía.")
    hits = [r for r in answerable if r.rank is not None and r.rank <= k]
    return len(hits) / len(answerable)
