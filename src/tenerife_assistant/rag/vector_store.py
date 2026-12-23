"""Almacenamiento y búsqueda de los fragmentos por su embedding."""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, Protocol

import chromadb
from chromadb.config import Settings as ChromaSettings
from chromadb.errors import NotFoundError

from tenerife_assistant.domain.models import Chunk, RetrievedChunk

_COLLECTION_NAME = "guide"


class VectorStore(Protocol):
    """Almacén de fragmentos en el que se busca por similitud."""

    def save(self, chunks: Sequence[Chunk], vectors: Sequence[Sequence[float]]) -> None:
        """Guarda los fragmentos con sus vectores y sustituye el índice anterior."""
        ...

    def search(self, vector: Sequence[float], k: int) -> list[RetrievedChunk]:
        """Devuelve los ``k`` fragmentos más parecidos, del más al menos parecido."""
        ...


class ChromaVectorStore:
    """Implementación de ``VectorStore`` que guarda el índice en disco con Chroma."""

    def __init__(self, path: Path) -> None:
        self._client = chromadb.PersistentClient(
            path=str(path),
            settings=ChromaSettings(anonymized_telemetry=False),
        )

    def save(self, chunks: Sequence[Chunk], vectors: Sequence[Sequence[float]]) -> None:
        """Guarda los fragmentos con sus vectores y sustituye el índice anterior.

        Raises:
            ValueError: si no hay fragmentos o no hay un vector por fragmento.
        """
        if not chunks or len(chunks) != len(vectors):
            raise ValueError(
                "Se necesita al menos un fragmento y un vector por cada uno."
            )

        self._delete_collection()
        collection = self._client.create_collection(
            name=_COLLECTION_NAME,
            embedding_function=None,
            configuration={"hnsw": {"space": "cosine"}},
        )
        collection.add(
            ids=[chunk.id for chunk in chunks],
            embeddings=[list(vector) for vector in vectors],
            documents=[chunk.text for chunk in chunks],
            metadatas=[self._to_metadata(chunk) for chunk in chunks],
        )

    def search(self, vector: Sequence[float], k: int) -> list[RetrievedChunk]:
        """Devuelve los ``k`` fragmentos más parecidos, del más al menos parecido.

        Raises:
            ValueError: si ``k`` es menor que 1.
        """
        if k < 1:
            raise ValueError("Se necesita al menos un fragmento a recuperar.")

        collection = self._client.get_collection(
            _COLLECTION_NAME, embedding_function=None
        )
        results = collection.query(query_embeddings=[list(vector)], n_results=k)
        return [
            RetrievedChunk(
                chunk=self._to_chunk(chunk_id, text, metadata), score=1 - distance
            )
            for chunk_id, text, metadata, distance in zip(
                results["ids"][0],
                results["documents"][0],
                results["metadatas"][0],
                results["distances"][0],
                strict=True,
            )
        ]

    def _delete_collection(self) -> None:
        try:
            self._client.delete_collection(_COLLECTION_NAME)
        except NotFoundError:
            pass

    @staticmethod
    def _to_metadata(chunk: Chunk) -> dict[str, str]:
        return {
            "zone": chunk.zone,
            "place": chunk.place,
            "pages": json.dumps(chunk.pages),
        }

    @staticmethod
    def _to_chunk(chunk_id: str, text: str, metadata: Mapping[str, Any]) -> Chunk:
        return Chunk(
            id=chunk_id,
            text=text,
            zone=metadata["zone"],
            place=metadata["place"],
            pages=tuple(json.loads(metadata["pages"])),
        )
