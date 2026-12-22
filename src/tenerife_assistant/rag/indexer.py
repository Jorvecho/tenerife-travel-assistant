"""Creación del índice a partir de los fragmentos de la guía."""

from __future__ import annotations

import logging
from collections.abc import Sequence

from tenerife_assistant.domain.models import Chunk
from tenerife_assistant.rag.embeddings import EmbeddingProvider
from tenerife_assistant.rag.vector_store import VectorStore

logger = logging.getLogger(__name__)


class GuideIndexer:
    """Calcula los embeddings de los fragmentos y los guarda en el índice."""

    def __init__(self, embeddings: EmbeddingProvider, store: VectorStore) -> None:
        self._embeddings = embeddings
        self._store = store

    def index(self, chunks: Sequence[Chunk]) -> None:
        """Indexa los fragmentos y sustituye el índice anterior."""
        vectors = self._embeddings.embed([chunk.text for chunk in chunks])
        self._store.save(chunks, vectors)
        logger.info("%d fragmentos indexados", len(chunks))
