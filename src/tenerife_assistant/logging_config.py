"""Configura el log de la aplicación."""

from __future__ import annotations

import logging
from pathlib import Path


def setup_logging() -> None:
    """Guarda el log."""
    Path("logs").mkdir(exist_ok=True)
    logging.basicConfig(
        filename="logs/assistant.log",
        level=logging.INFO,
        encoding="utf-8",
        format="%(asctime)s %(levelname)s: %(message)s",
    )
