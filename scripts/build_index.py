"""Procesa la guía en PDF, guarda sus fragmentos y crea el índice vectorial."""

from __future__ import annotations

import logging

from tenerife_assistant.config import load_settings
from tenerife_assistant.ingestion.chunker import SectionChunker
from tenerife_assistant.ingestion.cleaner import TextCleaner
from tenerife_assistant.ingestion.loader import PdfLoader
from tenerife_assistant.ingestion.pipeline import IngestionPipeline
from tenerife_assistant.rag.embeddings import OpenAIEmbeddings
from tenerife_assistant.rag.indexer import GuideIndexer
from tenerife_assistant.rag.vector_store import ChromaVectorStore


def main() -> None:
    """Ejecuta la ingesta y el indexado con la configuración por defecto."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    settings = load_settings()
    pipeline = IngestionPipeline(
        loader=PdfLoader(),
        cleaner=TextCleaner(),
        chunker=SectionChunker(max_chars=settings.ingestion.max_chunk_chars),
    )
    indexer = GuideIndexer(
        embeddings=OpenAIEmbeddings(settings.openai_api_key, settings.embedding),
        store=ChromaVectorStore(settings.index.path),
    )

    chunks = pipeline.run(settings.ingestion.guide_path, settings.ingestion.chunks_path)
    indexer.index(chunks)


if __name__ == "__main__":
    main()
