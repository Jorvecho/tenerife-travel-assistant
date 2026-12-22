"""División de la guía en fragmentos por lugar."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

from tenerife_assistant.domain.models import Chunk, Page
from tenerife_assistant.ingestion.guide_format import PLACE_BULLET, is_bullet


@dataclass(frozen=True)
class _Block:
    """Texto que no se debe partir, con las páginas de las que procede."""

    text: str
    pages: tuple[int, ...]


@dataclass
class _Section:
    """Lugar de la guía con sus bloques de texto."""

    zone: str
    place: str
    blocks: list[_Block] = field(default_factory=list)


class SectionChunker:
    """Crea un fragmento por lugar y divide los lugares largos entre párrafos."""

    def __init__(self, max_chars: int) -> None:
        self._max_chars = max_chars

    def split(self, pages: list[Page]) -> list[Chunk]:
        """Divide las páginas limpias en fragmentos con zona, lugar y páginas.

        Un párrafo más largo que ``max_chars`` se conserva entero.
        """
        return [
            Chunk(
                id=f"{_slugify(section.place)}-{index}",
                text="\n".join(block.text for block in group),
                zone=section.zone,
                place=section.place,
                pages=_merge_pages(group),
            )
            for section in _parse_sections(pages)
            for index, group in enumerate(self._group(section.blocks), start=1)
        ]

    def _group(self, blocks: list[_Block]) -> list[list[_Block]]:
        """Agrupa bloques consecutivos sin superar el tamaño máximo."""
        groups: list[list[_Block]] = []
        size = 0
        for block in blocks:
            if groups and size + len(block.text) + 1 <= self._max_chars:
                groups[-1].append(block)
                size += len(block.text) + 1
            else:
                groups.append([block])
                size = len(block.text)
        return groups


def _parse_sections(pages: list[Page]) -> list[_Section]:
    """Reparte las líneas entre los lugares según los títulos de la guía."""
    sections: list[_Section] = []
    zone = ""
    for page in pages:
        for line in page.text.splitlines():
            if line.isupper():
                zone = line
            elif line.startswith(PLACE_BULLET):
                sections.append(_Section(zone=zone, place=_parse_place(line)))
            elif sections:
                _add_line(sections[-1].blocks, _Block(line, (page.number,)))
    return sections


def _parse_place(title: str) -> str:
    """Convierte "• Isla Baja (Icod…):" en "Isla Baja"."""
    name = re.sub(r"\(.*?\)", "", title.removeprefix(PLACE_BULLET))
    return name.strip().removesuffix(":").rstrip()


def _add_line(blocks: list[_Block], line: _Block) -> None:
    """Añade la línea como bloque nuevo o la une al anterior si dependen."""
    separator = _separator(blocks[-1].text, line.text) if blocks else None
    if separator is None:
        blocks.append(line)
        return
    previous = blocks.pop()
    blocks.append(
        _Block(
            text=f"{previous.text}{separator}{line.text}",
            pages=_merge_pages([previous, line]),
        )
    )


def _separator(previous: str, line: str) -> str | None:
    """Devuelve cómo unir la línea al bloque anterior, o ``None`` si no se une."""
    last_line = previous.splitlines()[-1]
    if line[0].islower() and not is_bullet(line):
        return " "  # frase cortada por un salto de página
    if last_line.endswith(":"):
        return "\n"  # introducción de una lista
    if is_bullet(last_line) and not last_line.endswith(".") and not is_bullet(line):
        return "\n"  # nombre de un sitio seguido de su descripción
    return None


def _merge_pages(blocks: list[_Block]) -> tuple[int, ...]:
    return tuple(sorted({page for block in blocks for page in block.pages}))


def _slugify(place: str) -> str:
    """Convierte "El Médano" en "el-medano"."""
    ascii_name = unicodedata.normalize("NFKD", place).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_name.lower()).strip("-")
