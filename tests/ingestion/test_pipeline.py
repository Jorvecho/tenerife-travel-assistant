"""Tests del proceso completo de ingesta con la guía real."""

from pathlib import Path

from tenerife_assistant.config import IngestionSettings
from tenerife_assistant.ingestion.chunker import SectionChunker
from tenerife_assistant.ingestion.cleaner import TextCleaner
from tenerife_assistant.ingestion.loader import PdfLoader
from tenerife_assistant.ingestion.pipeline import IngestionPipeline
from tenerife_assistant.ingestion.storage import load_chunks


def test_run_saves_chunks_that_can_be_loaded_back(tmp_path: Path) -> None:
    settings = IngestionSettings()
    output = tmp_path / "processed" / "chunks.jsonl"
    pipeline = IngestionPipeline(
        PdfLoader(), TextCleaner(), SectionChunker(settings.max_chunk_chars)
    )

    chunks = pipeline.run(settings.guide_path, output)

    assert load_chunks(output) == chunks
    assert len({chunk.id for chunk in chunks}) == len(chunks)
    assert {chunk.zone for chunk in chunks} == {
        "ZONA NORTE",
        "ZONA SUR",
        "OTRAS VAINAS",
    }
    masca = next(chunk for chunk in chunks if chunk.place == "Masca")
    assert masca.pages == (22,)
