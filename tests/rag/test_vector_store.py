"""Tests de ChromaVectorStore con vectores pequeños escritos a mano."""

import pytest

from tenerife_assistant.domain.models import Chunk
from tenerife_assistant.rag.vector_store import ChromaVectorStore

BEACH = Chunk("playa-1", "Playa de arena.", "ZONA SUR", "Costa Adeje", (10, 11))
FOOD = Chunk("comida-1", "Guachinche típico.", "ZONA NORTE", "La Orotava", (5,))
VECTORS = [[1.0, 0.0], [0.0, 1.0]]


@pytest.fixture
def store(tmp_path) -> ChromaVectorStore:
    store = ChromaVectorStore(tmp_path)
    store.save([BEACH, FOOD], VECTORS)
    return store


@pytest.mark.parametrize(
    ("chunks", "vectors"), [([], []), ([BEACH, FOOD], [[1.0, 0.0]])]
)
def test_save_rejects_invalid_input(tmp_path, chunks, vectors):
    with pytest.raises(ValueError):
        ChromaVectorStore(tmp_path).save(chunks, vectors)


def test_search_orders_by_similarity(store):
    results = store.search([0.9, 0.1], k=2)

    assert [result.chunk for result in results] == [BEACH, FOOD]
    assert results[0].score > results[1].score


def test_search_score_is_cosine_similarity(store):
    results = store.search([1.0, 0.0], k=2)

    assert [result.score for result in results] == pytest.approx([1.0, 0.0], abs=1e-5)


def test_search_returns_only_k_results(store):
    assert len(store.search([1.0, 0.0], k=1)) == 1


def test_search_rejects_invalid_k(store):
    with pytest.raises(ValueError):
        store.search([1.0, 0.0], k=0)


def test_save_replaces_previous_index(store):
    store.save([FOOD], [[0.0, 1.0]])

    assert [result.chunk for result in store.search([1.0, 0.0], k=5)] == [FOOD]


def test_index_is_persisted_on_disk(store, tmp_path):
    reopened = ChromaVectorStore(tmp_path)

    assert reopened.search([1.0, 0.0], k=1)[0].chunk == BEACH
