"""Hace una pregunta al asistente desde la terminal."""

from __future__ import annotations

import sys

from tenerife_assistant.config import load_settings
from tenerife_assistant.conversation.memory import ConversationMemory
from tenerife_assistant.factory import create_assistant


def main() -> None:
    """Responde a la pregunta recibida como argumento."""
    if len(sys.argv) != 2:
        raise SystemExit('Uso: uv run python scripts/ask.py "¿Qué ver en Masca?"')

    memory = ConversationMemory()

    answer = create_assistant(load_settings()).answer(sys.argv[1], memory)
    print(answer.text)
    print("\nFuentes:", "; ".join(map(str, answer.citations)) or "ninguna")


if __name__ == "__main__":
    main()
