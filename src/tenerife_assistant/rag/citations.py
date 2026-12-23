"""Saca las fuentes que ha citado el modelo en su respuesta."""

from __future__ import annotations

from collections.abc import Sequence

from tenerife_assistant.domain.models import Chunk, Citation, RetrievedChunk


def to_citation(chunk: Chunk) -> Citation:
    """Crea la cita de un chunk."""
    return Citation(place=chunk.place, pages=chunk.pages)


def find_citations(
    text: str, retrieved: Sequence[RetrievedChunk]
) -> tuple[Citation, ...]:
    """Devuelve las citas de los chunks que aparecen en la respuesta.

    Solo miramos las páginas porque a veces el modelo cambia el nombre del lugar.
    """
    citations = []
    for item in retrieved:
        citation = to_citation(item.chunk)
        pages = ", ".join(str(page) for page in citation.pages)
        # Acaba en ] si va sola, o en ; si el modelo junta varias en un corchete
        is_cited = f"pág. {pages}]" in text or f"pág. {pages};" in text
        if is_cited and citation not in citations:
            citations.append(citation)
    return tuple(citations)
