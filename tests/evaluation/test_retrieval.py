"""Tests de las métricas de recuperación."""

import pytest

from tenerife_assistant.domain.models import Chunk, RetrievedChunk
from tenerife_assistant.evaluation.retrieval import (
    RetrievalQuestion,
    RetrievalResult,
    hit_rate,
    load_questions,
)


def make_result(expected: tuple[str, ...], *retrieved: str) -> RetrievalResult:
    chunks = tuple(
        RetrievedChunk(Chunk(f"c-{i}", "texto", "ZONA", place, (1,)), 0.5)
        for i, place in enumerate(retrieved)
    )
    return RetrievalResult(RetrievalQuestion("¿?", expected), chunks)


@pytest.mark.parametrize(
    ("expected", "rank"), [(("Masca",), 2), (("Teide", "Masca"), 1), (("Anaga",), None)]
)
def test_rank_is_the_position_of_the_first_hit(expected, rank):
    assert make_result(expected, "Teide", "Masca").rank == rank


def test_hit_rate_grows_with_k_and_ignores_unanswerable_questions():
    results = [
        make_result(("Teide",), "Teide", "Masca"),
        make_result(("Masca",), "Teide", "Masca"),
        make_result((), "Teide", "Masca"),
    ]

    assert hit_rate(results, k=1) == 0.5
    assert hit_rate(results, k=2) == 1.0


def test_hit_rate_needs_answerable_questions():
    with pytest.raises(ValueError):
        hit_rate([make_result((), "Teide")], k=1)


def test_load_questions(tmp_path):
    path = tmp_path / "questions.json"
    path.write_text(
        '[{"question": "¿Qué ver?", "places": ["Masca"]}]', encoding="utf-8"
    )

    assert load_questions(path) == [RetrievalQuestion("¿Qué ver?", ("Masca",))]
