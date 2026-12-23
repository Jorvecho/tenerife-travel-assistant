"""Guarda conversaciones de varios turnos para revisarlas a mano."""

from __future__ import annotations

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from tenerife_assistant.assistant import TouristAssistant
from tenerife_assistant.config import Settings, load_settings
from tenerife_assistant.factory import create_assistant, create_memory

_EVAL_DIR = Path(__file__).parent
_CONVERSATIONS_PATH = _EVAL_DIR / "conversations.json"
_RESULTS_DIR = _EVAL_DIR / "results"


@dataclass(frozen=True)
class Conversation:
    """Preguntas de una conversación y lo que se espera de las respuestas."""

    name: str
    turns: tuple[str, ...]
    expected: str


def main() -> None:
    """Mantiene todas las conversaciones y guarda un fichero Markdown."""
    if len(sys.argv) != 2:
        raise SystemExit(
            "Uso: uv run python eval/generate_conversations.py conversations_v1"
        )

    output = _RESULTS_DIR / f"{sys.argv[1]}.md"
    if output.exists():
        raise SystemExit(
            f"{output.name} ya existe: usa otro nombre para no perder tus notas."
        )

    settings = load_settings()
    assistant = create_assistant(settings)
    conversations = _load_conversations()

    with ThreadPoolExecutor(max_workers=4) as executor:
        sections = executor.map(
            lambda conversation: _run(conversation, assistant, settings), conversations
        )
        header = (
            f"# Conversaciones con el asistente\n\n"
            f"Modelo: `{settings.generation.model}` · "
            f"temperatura: {settings.generation.temperature} · "
            f"k: {settings.retrieval.k} · "
            f"límite del historial: {settings.conversation.max_history_tokens} tokens"
        )
        content = "\n\n".join([header, *sections])

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(content + "\n", encoding="utf-8")
    print(f"{len(conversations)} conversaciones guardadas en {output}")


def _load_conversations() -> list[Conversation]:
    items = json.loads(_CONVERSATIONS_PATH.read_text(encoding="utf-8"))
    return [
        Conversation(item["name"], tuple(item["turns"]), item["expected"])
        for item in items
    ]


def _run(
    conversation: Conversation, assistant: TouristAssistant, settings: Settings
) -> str:
    """Mantiene una conversación con su propia memoria y la devuelve en Markdown."""
    memory = create_memory(settings)
    parts = [f"## {conversation.name}", f"**Se espera:** {conversation.expected}"]
    for question in conversation.turns:
        answer = assistant.answer(question, memory)
        sources = "; ".join(map(str, answer.citations)) or "ninguna"
        parts += [
            f"### {question}",
            f"**Búsqueda:** {answer.search_query}",
            answer.text,
            f"**Fuentes:** {sources}",
        ]
    parts.append(
        "- ¿Entiende las referencias a lo anterior?: \n"
        "- ¿Es verdad según la guía?: \n"
        "- Notas: "
    )
    return "\n\n".join(parts)


if __name__ == "__main__":
    main()
