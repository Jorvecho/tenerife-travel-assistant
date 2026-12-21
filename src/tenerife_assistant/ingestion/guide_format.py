"""Convenciones de formato de la guía que comparten las etapas de la ingesta."""

from __future__ import annotations

import re

PLACE_BULLET = "•"

# La viñeta "o" va seguida de mayúscula; en minúscula es la conjunción.
_BULLET = re.compile(r"(?:[•▪-]|o(?=\s+[A-ZÁÉÍÓÚÑ]))\s")


def is_bullet(line: str) -> bool:
    """Indica si la línea empieza con una viñeta de cualquier nivel."""
    return _BULLET.match(line) is not None
