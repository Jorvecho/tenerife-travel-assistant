"""Tests de Retriever con embeddings simulados."""

import pytest

from tenerife_assistant.domain.models import Chunk
from tenerife_assistant.rag.retriever import Retriever
from tenerife_assistant.rag.vector_store import ChromaVectorStore

BEACH = Chunk("adeje-1", "Una playa de arena.", "ZONA SUR", "Costa Adeje", (10,))
FOOD = Chunk("orotava-1", "Un guachinche.", "ZONA NORTE", "La Orotava", (5,))


class FakeEmbeddings:
    """Devuelve un vector distinto según si el texto habla de playa."""

    def embed(self, texts):
        return [[1.0, 0.0] if "playa" in text else [0.0, 1.0] for text in texts]


@pytest.fixture
def retriever(tmp_path) -> Retriever:
    store = ChromaVectorStore(tmp_path)
    store.save([BEACH, FOOD], [[1.0, 0.0], [0.0, 1.0]])
    return Retriever(FakeEmbeddings(), store)


@pytest.mark.parametrize(
    ("query", "expected"), [("¿Dónde hay playa?", BEACH), ("¿Dónde ceno?", FOOD)]
)
def test_retrieve_returns_the_closest_chunk_first(retriever, query, expected):
    assert retriever.retrieve(query, k=2)[0].chunk == expected


def test_retrieve_returns_k_chunks(retriever):
    assert len(retriever.retrieve("¿Dónde hay playa?", k=1)) == 1
