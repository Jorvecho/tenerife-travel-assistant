"""Recuperación de los fragmentos relevantes para una pregunta."""

from __future__ import annotations

from tenerife_assistant.domain.models import RetrievedChunk
from tenerife_assistant.rag.embeddings import EmbeddingProvider
from tenerife_assistant.rag.vector_store import VectorStore


class Retriever:
    """Recupera los fragmentos más similares a una consulta."""

    def __init__(self, embeddings: EmbeddingProvider, store: VectorStore) -> None:
        self._embeddings = embeddings
        self._store = store

    def retrieve(self, query: str, k: int) -> list[RetrievedChunk]:
        """Recupera los fragmentos más similares a una consulta.

            Args:
                query: pregunta del usuario.
                k: número de fragmentos que se devuelven.
        """
        vector = self._embeddings.embed([query])[0]
        return self._store.search(vector, k)
