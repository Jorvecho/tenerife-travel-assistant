"""Chat por consola con el asistente de Tenerife Assistant."""

from tenerife_assistant.config import load_settings
from tenerife_assistant.conversation.memory import ConversationMemory
from tenerife_assistant.factory import create_assistant


def main() -> None:
    """Chat con el asistente desde la terminal."""
    memory = ConversationMemory()
    assistant = create_assistant(load_settings())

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
