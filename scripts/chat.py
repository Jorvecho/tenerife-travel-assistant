"""Chat por consola con el asistente de Tenerife Assistant."""

from tenerife_assistant.config import load_settings
from tenerife_assistant.factory import create_assistant, create_memory
from tenerife_assistant.logging_config import setup_logging


def main() -> None:
    """Chat con el asistente desde la terminal."""
    setup_logging()
    settings = load_settings()
    memory = create_memory(settings)
    assistant = create_assistant(settings)

    while True:
        question = input("(Tu): ")
        if question.lower() in ("salir", "exit", "quit"):
            break
        elif question.strip() == "":
            continue
        answer = assistant.answer(question, memory)
        print(answer.text)
        print("\nFuentes:", "; ".join(map(str, answer.citations)) or "ninguna")


if __name__ == "__main__":
    main()
