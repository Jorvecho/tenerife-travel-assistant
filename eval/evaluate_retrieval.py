"""Mide si la recuperación encuentra el lugar esperado con distintos valores de k."""

from __future__ import annotations

from pathlib import Path

from tenerife_assistant.config import load_settings
from tenerife_assistant.evaluation.retrieval import evaluate, hit_rate, load_questions
from tenerife_assistant.ingestion.storage import load_chunks
from tenerife_assistant.rag.embeddings import OpenAIEmbeddings
from tenerife_assistant.rag.retriever import Retriever
from tenerife_assistant.rag.vector_store import ChromaVectorStore

_QUESTIONS_PATH = Path(__file__).parent / "retrieval_questions.json"
_K_VALUES = (1, 2, 3, 4, 5)


def main() -> None:
    """Evalúa las preguntas y muestra el detalle y el resumen por consola."""
    settings = load_settings()
    questions = load_questions(_QUESTIONS_PATH)

    known_places = {c.place for c in load_chunks(settings.ingestion.chunks_path)}
    unknown = {place for q in questions for place in q.places} - known_places
    if unknown:
        raise SystemExit(f"Lugares que no existen en la guía: {sorted(unknown)}")

    retriever = Retriever(
        embeddings=OpenAIEmbeddings(settings.openai_api_key, settings.embedding),
        store=ChromaVectorStore(settings.index.path),
    )
    results = evaluate(retriever, questions, k=max(_K_VALUES))

    for result in results:
        print(f"\n{result.question.question}")
        print(f"  Esperado: {', '.join(result.question.places) or '(no está en la guía)'}")
        if result.question.places:
            print(f"  Posición del acierto: {result.rank or 'no aparece'}")
        for item in result.retrieved:
            print(f"    {item.score:.2f}  {item.chunk.id}")

    print("\nAciertos según k:")
    for k in _K_VALUES:
        print(f"  k={k}: {hit_rate(results, k):.0%}")


if __name__ == "__main__":
    main()
