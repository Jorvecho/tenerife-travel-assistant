"""Montaje de los componentes con las implementaciones reales."""

from __future__ import annotations

from tenerife_assistant.assistant import TouristAssistant
from tenerife_assistant.config import Settings
from tenerife_assistant.conversation.memory import ConversationMemory
from tenerife_assistant.conversation.tokens import TokenCounter
from tenerife_assistant.llm.openai_client import OpenAIClient
from tenerife_assistant.rag.embeddings import OpenAIEmbeddings
from tenerife_assistant.rag.query_rewriter import QueryRewriter
from tenerife_assistant.rag.retriever import Retriever
from tenerife_assistant.rag.vector_store import ChromaVectorStore
from tenerife_assistant.tools.executor import ToolExecutor, ToolSpec
from tenerife_assistant.tools.weather import WEATHER_SCHEMA, get_weather


def create_retriever(settings: Settings) -> Retriever:
    """Crea el buscador con OpenAI y el índice de Chroma."""
    return Retriever(
        embeddings=OpenAIEmbeddings(settings.openai_api_key, settings.embedding),
        store=ChromaVectorStore(settings.index.path),
    )


def create_assistant(settings: Settings) -> TouristAssistant:
    """Crea el asistente listo para responder preguntas."""
    llm = OpenAIClient(settings.openai_api_key, settings.generation)
    return TouristAssistant(
        retriever=create_retriever(settings),
        llm=llm,
        k=settings.retrieval.k,
        rewriter=QueryRewriter(llm),
        tools=ToolExecutor([ToolSpec(WEATHER_SCHEMA, get_weather)]),
    )


def create_memory(settings: Settings) -> ConversationMemory:
    """Crea la configuración de memoria para la conversación."""
    return ConversationMemory(
        token_counter=TokenCounter(settings.generation.model),
        max_tokens=settings.conversation.max_history_tokens,
    )
