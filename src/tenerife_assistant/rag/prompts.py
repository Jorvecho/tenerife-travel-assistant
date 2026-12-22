"""Instrucciones y prompt con los que el modelo responde a partir de la guía."""

from __future__ import annotations

from collections.abc import Sequence

from tenerife_assistant.domain.models import Chunk, RetrievedChunk

INSTRUCTIONS = """
Eres un asistente turístico experto en la isla de Tenerife.
Dirígete con tono amable y cercano a los turistas que te hacen preguntas sobre la isla.
Tienes acceso a una guía que te facilitará un montón de información sobre la isla.
Responde únicamente con lo que dice la guía, sin añadir opiniones ni detalles tuyos.
Si la guía no indica nada sobre la pregunta del turista, no inventes nada ni des alternativas.
Para responder una pregunta dirás el lugar y las páginas correspondientes de la guía, ejemplo:
<ejemplo>
    [La Orotava, pág. 8, 9]
    Este es el pueblo más bonito…
</ejemplo>
Pon cada dato debajo de la cita del fragmento del que sale.
"""


def build_prompt(question: str, retrieved: Sequence[RetrievedChunk]) -> str:
    """Une los fragmentos recuperados y la pregunta en un único prompt."""
    context = "\n\n".join(
        f"[{_format_source(item.chunk)}]\n{item.chunk.text}" for item in retrieved
    )
    return f"Fragmentos de la guía:\n\n{context}\n\nPregunta del turista:\n{question}"


def _format_source(chunk: Chunk) -> str:
    """Devuelve la cita del fragmento, por ejemplo "La Orotava, pág. 8, 9"."""
    pages = ", ".join(str(page) for page in chunk.pages)
    return f"{chunk.place}, pág. {pages}"
