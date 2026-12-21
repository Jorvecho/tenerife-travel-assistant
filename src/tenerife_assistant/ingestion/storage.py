"""Lectura y escritura de fragmentos en formato JSONL."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from tenerife_assistant.domain.models import Chunk


def save_chunks(chunks: list[Chunk], path: Path) -> None:
    """Guarda un fragmento por línea y crea la carpeta si no existe."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as file:
        for chunk in chunks:
            file.write(json.dumps(asdict(chunk), ensure_ascii=False) + "\n")


def load_chunks(path: Path) -> list[Chunk]:
    """Lee los fragmentos guardados con ``save_chunks``."""
    with path.open(encoding="utf-8") as file:
        rows = [json.loads(line) for line in file]
    return [Chunk(**{**row, "pages": tuple(row["pages"])}) for row in rows]
