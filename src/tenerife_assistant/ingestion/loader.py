"""Carga de la guía en PDF."""

from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader

from tenerife_assistant.domain.models import Page


class PdfLoader:
    """Extrae el texto de un PDF página a página."""

    def load(self, path: Path) -> list[Page]:
        """Devuelve las páginas del PDF en orden, numeradas desde 1.

        Las páginas sin texto se conservan para no alterar la numeración.

        Raises:
            FileNotFoundError: si el fichero no existe.
        """
        reader = PdfReader(path)
        return [
            Page(number=number, text=page.extract_text())
            for number, page in enumerate(reader.pages, start=1)
        ]
