"""Guarda las respuestas a las preguntas de evaluación para revisarlas a mano."""

from __future__ import annotations

import sys
from pathlib import Path

from tenerife_assistant.config import load_settings
from tenerife_assistant.conversation.memory import ConversationMemory
from tenerife_assistant.evaluation.retrieval import RetrievalQuestion, load_questions
from tenerife_assistant.factory import create_assistant, create_retriever

_EVAL_DIR = Path(__file__).parent
_QUESTIONS_PATH = _EVAL_DIR / "retrieval_questions.json"
_RESULTS_DIR = _EVAL_DIR / "results"


def main() -> None:
    """Responde a todas las preguntas y guarda un fichero Markdown."""
    if len(sys.argv) != 2:
        raise SystemExit("Uso: uv run python eval/generate_answers.py answers_v1")

    output = _RESULTS_DIR / f"{sys.argv[1]}.md"
    if output.exists():
        raise SystemExit(
            f"{output.name} ya existe: usa otro nombre para no perder tus notas."
        )

    settings = load_settings()
    assistant = create_assistant(settings)
    retriever = create_retriever(settings)

    sections = [
        f"# Respuestas del asistente\n\nModelo: `{settings.generation.model}` · "
        f"temperatura: {settings.generation.temperature} · k: {settings.retrieval.k}"
    ]
    for number, question in enumerate(load_questions(_QUESTIONS_PATH), start=1):
        memory = ConversationMemory()
        answer = assistant.answer(question.question, memory)
        retrieved = retriever.retrieve(question.question, settings.retrieval.k)
        context = "\n\n".join(f"**{r.chunk.id}**\n\n{r.chunk.text}" for r in retrieved)
        sections.append(
            f"## {number}. {question.question}\n\n"
            f"{answer.text}\n\n"
            f"**Fuentes:** {'; '.join(map(str, answer.citations)) or 'ninguna'}\n\n"
            f"**En la guía:** {_expected(question)}\n\n"
            f"<details><summary>Fragmentos que ha visto el modelo</summary>\n\n"
            f"{context}\n\n</details>\n\n"
            "- ¿Contesta a la pregunta?: \n"
            "- ¿Es verdad según la guía?: \n"
            "- Notas: "
        )

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n\n".join(sections) + "\n", encoding="utf-8")
    print(f"Respuestas guardadas en {output}")


def _expected(question: RetrievalQuestion) -> str:
    return ", ".join(question.places) or "no está; debería decirlo"


if __name__ == "__main__":
    main()
