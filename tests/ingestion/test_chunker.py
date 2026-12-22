"""Tests de la división en fragmentos."""

from tenerife_assistant.domain.models import Page
from tenerife_assistant.ingestion.chunker import SectionChunker


def test_split_creates_one_chunk_per_place_with_metadata() -> None:
    pages = [
        Page(1, "ZONA NORTE\n• La Orotava\nPueblo bonito."),
        Page(2, "ZONA SUR\n• Masca\nTiene un barranco."),
    ]

    chunks = SectionChunker(max_chars=900).split(pages)

    assert [(c.id, c.zone, c.place, c.pages) for c in chunks] == [
        ("la-orotava-1", "ZONA NORTE", "La Orotava", (1,)),
        ("masca-1", "ZONA SUR", "Masca", (2,)),
    ]
    assert chunks[0].text == "Pueblo bonito."


def test_split_joins_sentence_cut_by_page_break() -> None:
    pages = [
        Page(10, "• La Orotava\nId con la marea baja, si no"),
        Page(11, "tendréis poca playa."),
    ]

    [chunk] = SectionChunker(max_chars=900).split(pages)

    assert chunk.text == "Id con la marea baja, si no tendréis poca playa."
    assert chunk.pages == (10, 11)


def test_split_divides_long_places_between_paragraphs() -> None:
    pages = [Page(1, "• El Teide\nPrimer párrafo.\nSegundo párrafo.\nTercero.")]

    chunks = SectionChunker(max_chars=30).split(pages)

    assert [(c.id, c.text) for c in chunks] == [
        ("el-teide-1", "Primer párrafo."),
        ("el-teide-2", "Segundo párrafo.\nTercero."),
    ]


def test_split_keeps_site_name_with_its_description() -> None:
    pages = [Page(8, "• Anaga\nUna introducción.\no Playa de Benijo\nArena negra.")]

    chunks = SectionChunker(max_chars=35).split(pages)

    assert chunks[1].text == "o Playa de Benijo\nArena negra."


def test_split_keeps_paragraph_longer_than_limit() -> None:
    [chunk] = SectionChunker(max_chars=5).split([Page(1, "• Masca\nTexto largo.")])

    assert chunk.text == "Texto largo."


def test_split_ignores_parenthesis_in_place_and_accents_in_id() -> None:
    pages = [Page(12, "• El Médano (sur):\nPlaya.")]

    [chunk] = SectionChunker(max_chars=900).split(pages)

    assert chunk.place == "El Médano"
    assert chunk.id == "el-medano-1"
