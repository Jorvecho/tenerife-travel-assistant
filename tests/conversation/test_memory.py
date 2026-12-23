"""Tests de la memoria de la conversación."""

from tenerife_assistant.conversation.memory import ConversationMemory
from tenerife_assistant.domain.models import ChatMessage


class FakeCounter:
    """Cuenta una palabra como un token."""

    def count_tokens(self, text):
        return len(text.split())


def make_memory(max_tokens: int = 100) -> ConversationMemory:
    return ConversationMemory(FakeCounter(), max_tokens)


def contents(memory: ConversationMemory) -> list[str]:
    return [message.content for message in memory.messages]


def test_new_memory_is_empty():
    assert make_memory().messages == ()


def test_add_turn_saves_question_and_answer_with_their_roles():
    memory = make_memory()

    memory.add_turn("¿Qué ver en Masca?", "El barranco.")

    assert memory.messages == (
        ChatMessage("user", "¿Qué ver en Masca?"),
        ChatMessage("assistant", "El barranco."),
    )


def test_each_conversation_has_its_own_messages():
    first, second = make_memory(), make_memory()

    first.add_turn("¿Qué ver en Masca?", "El barranco.")

    assert second.messages == ()


def test_messages_that_fit_exactly_are_kept_in_order():
    memory = make_memory(max_tokens=8)

    memory.add_turn("Pregunta 1", "Respuesta 1")
    memory.add_turn("Pregunta 2", "Respuesta 2")

    assert contents(memory) == [
        "Pregunta 1",
        "Respuesta 1",
        "Pregunta 2",
        "Respuesta 2",
    ]


def test_oldest_turn_is_removed_when_the_limit_is_exceeded():
    memory = make_memory(max_tokens=8)

    for number in (1, 2, 3):
        memory.add_turn(f"Pregunta {number}", f"Respuesta {number}")

    assert contents(memory) == [
        "Pregunta 2",
        "Respuesta 2",
        "Pregunta 3",
        "Respuesta 3",
    ]


def test_several_turns_are_removed_if_the_new_one_is_long():
    memory = make_memory(max_tokens=8)
    memory.add_turn("Pregunta 1", "Respuesta 1")
    memory.add_turn("Pregunta 2", "Respuesta 2")

    memory.add_turn("Pregunta 3", "una respuesta de seis palabras justas")

    assert contents(memory) == ["Pregunta 3", "una respuesta de seis palabras justas"]


def test_last_turn_is_kept_even_if_it_exceeds_the_limit():
    memory = make_memory(max_tokens=3)

    memory.add_turn("Pregunta larga", "Respuesta muy larga")

    assert contents(memory) == ["Pregunta larga", "Respuesta muy larga"]
