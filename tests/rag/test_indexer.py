"""Tests de GuideIndexer con embeddings simulados."""

from tenerife_assistant.domain.models import Chunk
from tenerife_assistant.rag.indexer import GuideIndexer
from tenerife_assistant.rag.vector_store import ChromaVectorStore


class FakeEmbeddings:
    """Devuelve un vector distinto según si el texto habla de playa."""

    def embed(self, texts):
        return [[1.0, 0.0] if "playa" in text else [0.0, 1.0] for text in texts]


def test_index_stores_each_chunk_with_its_vector(tmp_path):
    beach = Chunk("adeje-1", "Una playa de arena.", "ZONA SUR", "Costa Adeje", (10,))
    food = Chunk("orotava-1", "Un guachinche.", "ZONA NORTE", "La Orotava", (5,))
    store = ChromaVectorStore(tmp_path)

    GuideIndexer(FakeEmbeddings(), store).index([food, beach])

    assert store.search([1.0, 0.0], k=1)[0].chunk == beach
    assert store.search([0.0, 1.0], k=1)[0].chunk == food
