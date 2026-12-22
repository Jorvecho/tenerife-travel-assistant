"""Hace una pregunta al asistente desde la terminal."""

from __future__ import annotations

import sys

from tenerife_assistant.assistant import TouristAssistant
from tenerife_assistant.config import load_settings
from tenerife_assistant.llm.openai_client import OpenAIClient
from tenerife_assistant.rag.embeddings import OpenAIEmbeddings
from tenerife_assistant.rag.retriever import Retriever
from tenerife_assistant.rag.vector_store import ChromaVectorStore


def main() -> None:
    """Responde a la pregunta recibida como argumento."""
    if len(sys.argv) != 2:
        raise SystemExit('Uso: uv run python scripts/ask.py "¿Qué ver en Masca?"')

    settings = load_settings()
    assistant = TouristAssistant(
        retriever=Retriever(
            embeddings=OpenAIEmbeddings(settings.openai_api_key, settings.embedding),
            store=ChromaVectorStore(settings.index.path),
        ),
        llm=OpenAIClient(settings.openai_api_key, settings.generation),
        k=settings.retrieval.k,
    )
    answer = assistant.answer(sys.argv[1])
    print(answer.text)
    print("\nFuentes:", "; ".join(map(str, answer.citations)) or "ninguna")


if __name__ == "__main__":
    main()
