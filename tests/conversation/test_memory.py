"""Tests de la memoria de la conversación."""

from tenerife_assistant.conversation.memory import ConversationMemory
from tenerife_assistant.domain.models import ChatMessage


def test_new_memory_is_empty():
    assert ConversationMemory().messages == ()


def test_add_turn_saves_question_and_answer_with_their_roles():
    memory = ConversationMemory()

    memory.add_turn("¿Qué ver en Masca?", "El barranco.")

    assert memory.messages == (
        ChatMessage("user", "¿Qué ver en Masca?"),
        ChatMessage("assistant", "El barranco."),
    )


def test_messages_keep_the_order_of_the_conversation():
    memory = ConversationMemory()

    memory.add_turn("Pregunta 1", "Respuesta 1")
    memory.add_turn("Pregunta 2", "Respuesta 2")

    assert [message.content for message in memory.messages] == [
        "Pregunta 1",
        "Respuesta 1",
        "Pregunta 2",
        "Respuesta 2",
    ]


def test_each_conversation_has_its_own_messages():
    first, second = ConversationMemory(), ConversationMemory()

    first.add_turn("¿Qué ver en Masca?", "El barranco.")

    assert second.messages == ()
