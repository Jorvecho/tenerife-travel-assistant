"""Tests de la carga del PDF."""

from pathlib import Path

import pytest

from tenerife_assistant.ingestion.loader import PdfLoader

GUIDE_PATH = Path(__file__).parents[2] / "data" / "raw" / "TENERIFE.pdf"


def test_load_returns_all_pages_numbered_from_one() -> None:
    pages = PdfLoader().load(GUIDE_PATH)

    assert [page.number for page in pages] == list(range(1, 26))


def test_load_extracts_text_with_accents() -> None:
    pages = PdfLoader().load(GUIDE_PATH)

    assert "TENERIFE – LUGARES DE INTERÉS" in pages[0].text


def test_load_fails_if_file_does_not_exist(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        PdfLoader().load(tmp_path / "no_existe.pdf")
