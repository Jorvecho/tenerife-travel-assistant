"""Tests de TouristAssistant sin llamadas reales a la API."""

import pytest

from tenerife_assistant.assistant import TouristAssistant
from tenerife_assistant.conversation.memory import ConversationMemory
from tenerife_assistant.domain.models import (
    Answer,
    ChatMessage,
    Chunk,
    Citation,
    RetrievedChunk,
)
from tenerife_assistant.rag.prompts import INSTRUCTIONS
from tenerife_assistant.tools.executor import ToolExecutor

MASCA = Chunk("masca-1", "Tiene un barranco.", "ZONA SUR", "Masca", (22,))


class FakeCounter:
    """Considera que ningún texto ocupa tokens."""

    def count_tokens(self, text):
        return 0


def make_memory() -> ConversationMemory:
    return ConversationMemory(FakeCounter(), max_tokens=100)


class FakeRewriter:
    """Devuelve una frase de búsqueda fija y guarda lo que recibe."""

    def __init__(self):
        self.calls = []

    def rewrite(self, question, history=()):
        self.calls.append((question, history))
        return "Qué ver en Masca"


class FakeRetriever:
    """Devuelve siempre el mismo fragmento y guarda lo que le piden."""

    def __init__(self):
        self.calls = []

    def retrieve(self, query, k):
        self.calls.append((query, k))
        return [RetrievedChunk(MASCA, 0.5)]


class FakeLLM:
    """Devuelve una respuesta fija y guarda lo que recibe."""

    def __init__(self):
        self.prompt = None
        self.instructions = None
        self.history = None
        self.tools = None

    def generate(self, prompt, instructions=None, history=(), tools=None):
        self.prompt = prompt
        self.instructions = instructions
        self.history = history
        self.tools = tools
        return "[Masca, pág. 22]\nVe al barranco."


@pytest.fixture
def rewriter():
    return FakeRewriter()


@pytest.fixture
def retriever():
    return FakeRetriever()


@pytest.fixture
def llm():
    return FakeLLM()


@pytest.fixture
def tools():
    return ToolExecutor([])


@pytest.fixture
def assistant(rewriter, retriever, llm, tools):
    return TouristAssistant(
        rewriter=rewriter, retriever=retriever, llm=llm, k=4, tools=tools
    )


def test_answer_returns_the_model_response_with_its_citations(assistant):
    assert assistant.answer("¿Qué ver?", make_memory()) == Answer(
        text="[Masca, pág. 22]\nVe al barranco.",
        citations=(Citation("Masca", (22,)),),
        search_query="Qué ver en Masca",
    )


def test_answer_searches_the_rewritten_question(assistant, rewriter, retriever):
    memory = make_memory()
    memory.add_turn("Háblame de Masca", "Es un pueblo con un barranco.")
    history = memory.messages

    assistant.answer("¿Qué ver?", memory)

    assert rewriter.calls == [("¿Qué ver?", history)]
    assert retriever.calls == [("Qué ver en Masca", 4)]


def test_answer_sends_chunks_question_and_instructions(assistant, llm):
    assistant.answer("¿Qué ver?", make_memory())

    assert "Tiene un barranco." in llm.prompt
    assert "¿Qué ver?" in llm.prompt
    assert llm.instructions.startswith(INSTRUCTIONS)


def test_answer_lets_the_model_use_the_tools(assistant, llm, tools):
    assistant.answer("¿Lloverá mañana?", make_memory())

    assert llm.tools is tools


def test_answer_sends_the_previous_messages(assistant, llm):
    memory = make_memory()
    memory.add_turn("Hola", "¡Hola! ¿Qué te apetece ver?")

    assistant.answer("¿Qué ver?", memory)

    assert llm.history == (
        ChatMessage("user", "Hola"),
        ChatMessage("assistant", "¡Hola! ¿Qué te apetece ver?"),
    )


def test_answer_saves_the_question_without_the_chunks(assistant):
    memory = make_memory()

    assistant.answer("¿Qué ver?", memory)

    assert memory.messages == (
        ChatMessage("user", "¿Qué ver?"),
        ChatMessage("assistant", "[Masca, pág. 22]\nVe al barranco."),
    )
