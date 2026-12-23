"""Modelos de datos que comparten las capas del asistente."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class Page:
    """Texto de una página de la guía."""

    number: int
    text: str


@dataclass(frozen=True)
class Chunk:
    """Fragmento de la guía con los metadatos necesarios para citarlo.

    Attributes:
        id: identificador único del fragmento.
        text: contenido del fragmento.
        zone: zona de la guía, por ejemplo "ZONA NORTE".
        place: lugar o apartado dentro de la zona, por ejemplo "La Orotava".
        pages: páginas del PDF de las que procede el texto.
    """

    id: str
    text: str
    zone: str
    place: str
    pages: tuple[int, ...]


@dataclass(frozen=True)
class RetrievedChunk:
    """Fragmento recuperado en una búsqueda, con su parecido a la pregunta.

    Attributes:
        chunk: fragmento encontrado.
        score: similitud coseno; cuanto más alta, más se parece.
    """

    chunk: Chunk
    score: float


@dataclass(frozen=True)
class Citation:
    """Parte de la guía de la que sale un dato."""

    place: str
    pages: tuple[int, ...]

    def __str__(self) -> str:
        """Devuelve la cita como texto, por ejemplo "La Orotava, pág. 8, 9"."""
        return f"{self.place}, pág. {', '.join(str(page) for page in self.pages)}"


@dataclass(frozen=True)
class Answer:
    """Respuesta del asistente.

    Attributes:
        text: respuesta para el turista.
        citations: partes de la guía que cita; vacío si no cita ninguna.
        search_query: frase con la que se ha buscado en la guía.
    """

    text: str
    citations: tuple[Citation, ...]
    search_query: str


@dataclass(frozen=True)
class ChatMessage:
    """Mensaje de una conversación.

    Attributes:
        role: quién habla, el turista ("user") o el asistente ("assistant").
        content: texto del mensaje.
    """

    role: Literal["user", "assistant"]
    content: str


@dataclass(frozen=True)
class WeatherForecast:
    """Predicción del tiempo de un día en un lugar.

    Attributes:
        place: lugar de la predicción.
        date: día en formato AAAA-MM-DD.
        description: estado del cielo, por ejemplo "nublado".
        max_temperature: temperatura máxima en grados.
        min_temperature: temperatura mínima en grados.
        rain_probability: probabilidad de lluvia, de 0 a 100.
        max_wind: viento máximo en km/h.
    """

    place: str
    date: str
    description: str
    max_temperature: float
    min_temperature: float
    rain_probability: int
    max_wind: float
