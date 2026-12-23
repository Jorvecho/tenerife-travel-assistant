"""Tests de las citas de las respuestas."""

from tenerife_assistant.domain.models import Chunk, Citation, RetrievedChunk
from tenerife_assistant.rag.citations import find_citations

RETRIEVED = [
    RetrievedChunk(Chunk(chunk_id, "texto", "ZONA", place, pages), 0.5)
    for chunk_id, place, pages in [
        ("isla-baja-1", "Isla Baja", (12,)),
        ("isla-baja-2", "Isla Baja", (12,)),
        ("la-orotava-1", "La Orotava", (8, 9)),
    ]
]


def test_citation_is_shown_with_place_and_pages():
    assert str(Citation("La Orotava", (8, 9))) == "La Orotava, pág. 8, 9"


def test_find_citations_returns_only_the_cited_ones_without_repeating():
    text = "[Isla Baja, pág. 12]\nUn drago.\n[Isla Baja, pág. 12]\nGarachico."

    assert find_citations(text, RETRIEVED) == (Citation("Isla Baja", (12,)),)


def test_find_citations_ignores_invented_ones():
    assert find_citations("[Masca, pág. 99]\nAlgo.", RETRIEVED) == ()


def test_find_citations_is_empty_without_citations():
    assert find_citations("La guía no lo dice.", RETRIEVED) == ()


def test_find_citations_reads_several_in_the_same_brackets():
    text = "[Isla Baja, pág. 12; La Orotava, pág. 8, 9]\nDos sitios."

    assert find_citations(text, RETRIEVED) == (
        Citation("Isla Baja", (12,)),
        Citation("La Orotava", (8, 9)),
    )


def test_find_citations_works_if_the_model_changes_the_name():
    text = "[Santa Cruz, pág. 8, 9]\nUn pueblo."

    assert find_citations(text, RETRIEVED) == (Citation("La Orotava", (8, 9)),)
