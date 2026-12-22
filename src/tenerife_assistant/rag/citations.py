"""Citas de la guía que aparecen en las respuestas."""

from __future__ import annotations

from collections.abc import Sequence

from tenerife_assistant.domain.models import Chunk, Citation, RetrievedChunk


def to_citation(chunk: Chunk) -> Citation:
    """Crea la cita que corresponde a un fragmento."""
    return Citation(place=chunk.place, pages=chunk.pages)


def find_citations(
    text: str, retrieved: Sequence[RetrievedChunk]
) -> tuple[Citation, ...]:
    """Devuelve, sin repetir, las citas del texto que son de fragmentos recuperados.

    Una cita inventada por el modelo no coincide con ningún fragmento y se ignora.
    """
    candidates = dict.fromkeys(to_citation(item.chunk) for item in retrieved)
    return tuple(citation for citation in candidates if f"[{citation}]" in text)
