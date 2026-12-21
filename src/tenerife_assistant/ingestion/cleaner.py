"""Limpieza del texto extraído del PDF."""

from __future__ import annotations

import re

_LABEL = r"(?:vídeo|ubicación|web|Tripadvisor)"

# Marcas de enlaces que en el PDF no llevan URL: "[vídeo - ubicación]",
# "(ubicación)" y "- ubicación –".
_LINK_MARKS = re.compile(
    rf"(?:\s*[–-])?\s*\[{_LABEL}(?:\s*-\s*{_LABEL})*\]"
    r"|\s*\(ubicación\)"
    r"|\s*[–-]\s*ubicación(?:\s*[–-])?"
)

# La viñeta "o" va seguida de mayúscula; en minúscula es la conjunción.
_BULLET = re.compile(r"(?:[•▪-]|o(?=\s+[A-ZÁÉÍÓÚÑ]))\s")

_PLACE_BULLET = "•"

# Una línea más corta que esto termina ahí; no la ha partido el margen.
_MIN_WRAPPED_LENGTH = 55


class TextCleaner:
    """Une las líneas partidas por el margen y elimina las marcas de enlaces."""

    def clean(self, text: str) -> str:
        """Devuelve el texto limpio, con un párrafo o viñeta por línea."""
        lines = [" ".join(line.split()) for line in text.splitlines()]
        # Se unen antes las líneas porque algunas marcas ocupan dos.
        joined = self._join_wrapped_lines(lines)
        return "\n".join(_LINK_MARKS.sub("", line) for line in joined)

    def _join_wrapped_lines(self, lines: list[str]) -> list[str]:
        joined: list[str] = []
        previous = ""
        for line in lines:
            if line and self._is_continuation(previous, line):
                joined[-1] = f"{joined[-1]} {line}"
            elif line:
                joined.append(line)
            previous = line
        return joined

    @staticmethod
    def _is_continuation(previous: str, line: str) -> bool:
        return (
            len(previous) >= _MIN_WRAPPED_LENGTH
            and not previous.startswith(_PLACE_BULLET)
            and not previous.endswith((".", ":"))
            and not _BULLET.match(line)
        )
