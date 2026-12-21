"""Proceso completo de ingesta de la guía."""

from __future__ import annotations

import logging
from pathlib import Path

from tenerife_assistant.domain.models import Chunk, Page
from tenerife_assistant.ingestion.chunker import SectionChunker
from tenerife_assistant.ingestion.cleaner import TextCleaner
from tenerife_assistant.ingestion.loader import PdfLoader
from tenerife_assistant.ingestion.storage import save_chunks

logger = logging.getLogger(__name__)


class IngestionPipeline:
    """Encadena la carga, la limpieza, la división y el guardado de la guía."""

    def __init__(
        self, loader: PdfLoader, cleaner: TextCleaner, chunker: SectionChunker
    ) -> None:
        self._loader = loader
        self._cleaner = cleaner
        self._chunker = chunker

    def run(self, source: Path, output: Path) -> list[Chunk]:
        """Procesa el PDF, guarda los fragmentos en ``output`` y los devuelve."""
        pages = self._loader.load(source)
        clean_pages = [
            Page(number=page.number, text=self._cleaner.clean(page.text))
            for page in pages
        ]
        chunks = self._chunker.split(clean_pages)
        save_chunks(chunks, output)
        logger.info(
            "%d páginas procesadas, %d fragmentos guardados en %s",
            len(pages),
            len(chunks),
            output,
        )
        return chunks
