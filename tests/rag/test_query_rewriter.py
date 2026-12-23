"""Tests de QueryRewriter con un modelo simulado."""

import pytest

from tenerife_assistant.domain.models import ChatMessage
from tenerife_assistant.rag.prompts import REWRITE_INSTRUCTIONS
from tenerife_assistant.rag.query_rewriter import QueryRewriter

HISTORY = (
    ChatMessage("user", "¿Qué ver en La Orotava?"),
    ChatMessage("assistant", "La Casa de los Balcones."),
)


class FakeLLM:
    """Devuelve una respuesta fija y guarda lo que recibe."""

    def __init__(self, response):
        self.response = response
        self.prompt = None
        self.instructions = None
        self.history = None

    def generate(self, prompt, instructions=None, history=()):
        self.prompt = prompt
        self.instructions = instructions
        self.history = history
        return self.response


def test_rewrite_returns_the_search_query_without_extra_spaces():
    rewriter = QueryRewriter(FakeLLM("Playas de La Orotava\n"))

    assert rewriter.rewrite("¿Y tiene playas?", HISTORY) == "Playas de La Orotava"


def test_rewrite_sends_question_history_and_instructions():
    llm = FakeLLM("Playas de La Orotava")

    QueryRewriter(llm).rewrite("¿Y tiene playas?", HISTORY)

    assert "¿Y tiene playas?" in llm.prompt
    assert llm.history == HISTORY
    assert llm.instructions == REWRITE_INSTRUCTIONS


@pytest.mark.parametrize("response", ["", "  \n"])
def test_rewrite_keeps_the_question_if_the_model_returns_nothing(response):
    rewriter = QueryRewriter(FakeLLM(response))

    assert rewriter.rewrite("¿Y tiene playas?", HISTORY) == "¿Y tiene playas?"
