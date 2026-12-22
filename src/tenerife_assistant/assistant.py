"""Asistente turístico que responde a partir de la guía."""

from __future__ import annotations

from tenerife_assistant.llm.base import LLMClient
from tenerife_assistant.rag.prompts import INSTRUCTIONS, build_prompt
from tenerife_assistant.rag.retriever import Retriever


class TouristAssistant:
    """Busca en la guía los fragmentos relevantes y responde con ellos."""

    def __init__(self, retriever: Retriever, llm: LLMClient, k: int) -> None:
        self._retriever = retriever
        self._llm = llm
        self._k = k

    def answer(self, question: str) -> str:
        """Responde a la pregunta del turista con la información de la guía."""
        retrieved_chunks = self._retriever.retrieve(question, self._k)
        prompt = build_prompt(question, retrieved_chunks)
        return self._llm.generate(prompt, INSTRUCTIONS)
