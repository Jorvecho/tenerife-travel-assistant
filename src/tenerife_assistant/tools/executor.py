"""Ejecuta las herramientas que pide el modelo."""

from __future__ import annotations

import json
import logging
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass
from typing import Any

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ToolSpec:
    """Une la función de una herramienta con el esquema que lee el modelo."""

    schema: dict[str, Any]
    function: Callable[..., Any]

    @property
    def name(self) -> str:
        """Nombre con el que el modelo pide la herramienta."""
        return self.schema["name"]


class ToolExecutor:
    """Llama a la herramienta que pide el modelo y lo apunta en el log."""

    def __init__(self, tools: Sequence[ToolSpec]) -> None:
        self._tools = {tool.name: tool for tool in tools}

    @property
    def schemas(self) -> list[dict[str, Any]]:
        """Devuelve los esquemas de todas las herramientas."""
        return [tool.schema for tool in self._tools.values()]

    def execute(self, name: str, arguments: str) -> str:
        """Ejecuta una herramienta y devuelve el resultado en JSON.

        Args:
            name: nombre de la herramienta.
            arguments: datos para la función, en JSON.
        """
        try:
            if name not in self._tools:
                raise ValueError(f"No existe la herramienta {name}")

            data = self._tools[name].function(**json.loads(arguments))
            result = {"ok": True, "data": asdict(data)}
            logger.info("%s %s: correcto", name, arguments)
        except Exception as exc:
            result = {"ok": False, "error": str(exc)}
            logger.warning("%s %s: %s", name, arguments, exc)

        return json.dumps(result, ensure_ascii=False)
