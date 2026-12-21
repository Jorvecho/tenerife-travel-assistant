"""Procesa la guía en PDF y guarda sus fragmentos en ``chunks.jsonl``."""

from __future__ import annotations

import logging

from tenerife_assistant.config import IngestionSettings
from tenerife_assistant.ingestion.chunker import SectionChunker
from tenerife_assistant.ingestion.cleaner import TextCleaner
from tenerife_assistant.ingestion.loader import PdfLoader
from tenerife_assistant.ingestion.pipeline import IngestionPipeline


def main() -> None:
    """Ejecuta la ingesta con la configuración por defecto."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    settings = IngestionSettings()
    pipeline = IngestionPipeline(
        loader=PdfLoader(),
        cleaner=TextCleaner(),
        chunker=SectionChunker(max_chars=settings.max_chunk_chars),
    )
    pipeline.run(settings.guide_path, settings.chunks_path)


if __name__ == "__main__":
    main()
