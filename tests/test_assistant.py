"""Tests de TouristAssistant sin llamadas reales a la API."""

import pytest

from tenerife_assistant.assistant import TouristAssistant
from tenerife_assistant.domain.models import Answer, Chunk, Citation, RetrievedChunk
from tenerife_assistant.rag.prompts import INSTRUCTIONS

MASCA = Chunk("masca-1", "Tiene un barranco.", "ZONA SUR", "Masca", (22,))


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

    def generate(self, prompt, instructions=None):
        self.prompt = prompt
        self.instructions = instructions
        return "[Masca, pág. 22]\nVe al barranco."


@pytest.fixture
def retriever():
    return FakeRetriever()


@pytest.fixture
def llm():
    return FakeLLM()


@pytest.fixture
def assistant(retriever, llm):
    return TouristAssistant(retriever, llm, k=4)


def test_answer_returns_the_model_response_with_its_citations(assistant):
    assert assistant.answer("¿Qué ver?") == Answer(
        text="[Masca, pág. 22]\nVe al barranco.",
        citations=(Citation("Masca", (22,)),),
    )


def test_answer_searches_the_question_with_the_configured_k(assistant, retriever):
    assistant.answer("¿Qué ver?")

    assert retriever.calls == [("¿Qué ver?", 4)]


def test_answer_sends_chunks_question_and_instructions(assistant, llm):
    assistant.answer("¿Qué ver?")

    assert "Tiene un barranco." in llm.prompt
    assert "¿Qué ver?" in llm.prompt
    assert llm.instructions == INSTRUCTIONS
