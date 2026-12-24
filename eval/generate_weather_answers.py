"""Guarda las respuestas sobre el tiempo y las llamadas a la herramienta."""

from __future__ import annotations

import json
import logging
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from tenerife_assistant.assistant import TouristAssistant
from tenerife_assistant.config import Settings, load_settings
from tenerife_assistant.factory import create_assistant, create_memory
from tenerife_assistant.tools import executor

_EVAL_DIR = Path(__file__).parent
_QUESTIONS_PATH = _EVAL_DIR / "weather_questions.json"
_RESULTS_DIR = _EVAL_DIR / "results"


@dataclass(frozen=True)
class WeatherQuestion:
    """Pregunta de prueba y lo que se espera del asistente."""

    question: str
    uses_tool: bool
    expected: str


class ToolLog(logging.Handler):
    """Guarda en una lista lo que ToolExecutor escribe en el log."""

    def __init__(self) -> None:
        super().__init__()
        self.lines: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        """Añade una línea por cada intento."""
        self.lines.append(record.getMessage())


def main() -> None:
    """Hace todas las preguntas y guarda un fichero Markdown."""
    if len(sys.argv) != 2:
        raise SystemExit(
            "Uso: uv run python eval/generate_weather_answers.py weather_v1"
        )

    output = _RESULTS_DIR / f"{sys.argv[1]}.md"
    if output.exists():
        raise SystemExit(
            f"{output.name} ya existe: usa otro nombre para no perder tus notas."
        )

    tool_log = ToolLog()
    executor.logger.addHandler(tool_log)
    executor.logger.setLevel(logging.INFO)

    settings = load_settings()
    assistant = create_assistant(settings)
    questions = _load_questions()

    sections = []
    correct = 0
    for item in questions:
        tool_log.lines.clear()
        sections.append(_run(item, assistant, settings, tool_log))
        correct += bool(tool_log.lines) == item.uses_tool

    header = (
        f"# Preguntas sobre el tiempo\n\n"
        f"Modelo: `{settings.generation.model}` · "
        f"temperatura: {settings.generation.temperature} · "
        f"fecha de la prueba: {date.today().isoformat()}\n\n"
        f"Usa la herramienta cuando debe: {correct} de {len(questions)}"
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n\n".join([header, *sections]) + "\n", encoding="utf-8")
    print(f"{len(questions)} respuestas guardadas en {output}")


def _load_questions() -> list[WeatherQuestion]:
    items = json.loads(_QUESTIONS_PATH.read_text(encoding="utf-8"))
    return [WeatherQuestion(**item) for item in items]


def _run(
    item: WeatherQuestion,
    assistant: TouristAssistant,
    settings: Settings,
    tool_log: ToolLog,
) -> str:
    """Hace una pregunta con la memoria vacía y la devuelve en Markdown."""
    answer = assistant.answer(item.question, create_memory(settings))
    calls = "\n".join(f"- `{line}`" for line in tool_log.lines) or "- ninguna"
    return "\n\n".join(
        [
            f"## {item.question}",
            f"**Se espera:** {item.expected}",
            f"**Llamadas a la herramienta:**\n\n{calls}",
            answer.text,
            "- ¿Llama bien a la herramienta?: \n"
            "- ¿La respuesta coincide con los datos?: \n"
            "- Notas: ",
        ]
    )


if __name__ == "__main__":
    main()
