"""Asistente turístico que responde a partir de la guía."""

from __future__ import annotations

from datetime import date

from tenerife_assistant.conversation.memory import ConversationMemory
from tenerife_assistant.domain.models import Answer
from tenerife_assistant.llm.base import LLMClient
from tenerife_assistant.rag.citations import find_citations
from tenerife_assistant.rag.prompts import build_instructions, build_prompt
from tenerife_assistant.rag.query_rewriter import QueryRewriter
from tenerife_assistant.rag.retriever import Retriever
from tenerife_assistant.tools.executor import ToolExecutor


class TouristAssistant:
    """Busca en la guía los fragmentos relevantes y responde con ellos."""

    def __init__(
        self,
        retriever: Retriever,
        llm: LLMClient,
        k: int,
        rewriter: QueryRewriter,
        tools: ToolExecutor,
    ) -> None:
        self._retriever = retriever
        self._llm = llm
        self._k = k
        self._rewriter = rewriter
        self._tools = tools

    def answer(self, question: str, memory: ConversationMemory) -> Answer:
        """Responde a la pregunta del turista con la información de la guía."""
        rewritten_question = self._rewriter.rewrite(question, memory.messages)
        retrieved_chunks = self._retriever.retrieve(rewritten_question, self._k)
        prompt = build_prompt(question, retrieved_chunks)
        text = self._llm.generate(
            prompt,
            build_instructions(date.today()),
            history=memory.messages,
            tools=self._tools,
        )
        memory.add_turn(question, text)
        return Answer(
            text=text,
            citations=find_citations(text, retrieved_chunks),
            search_query=rewritten_question,
        )
