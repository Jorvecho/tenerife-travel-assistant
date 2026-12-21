"""Tests de la limpieza del texto."""

import pytest

from tenerife_assistant.ingestion.cleaner import TextCleaner


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("o Plaza de España [vídeo - ubicación]", "o Plaza de España"),
        ("Plaza de la Concepción [ubicación], donde", "Plaza de la Concepción, donde"),
        ("Volver a la playa (ubicación).", "Volver a la playa."),
        ("Plaza Weyler - ubicación –; ir hacia", "Plaza Weyler; ir hacia"),
        ("en Tenerife, de hecho) – [vídeo].", "en Tenerife, de hecho)."),
    ],
)
def test_clean_removes_link_marks(raw: str, expected: str) -> None:
    assert TextCleaner().clean(raw) == expected


def test_clean_removes_mark_split_between_lines() -> None:
    raw = (
        "hace buen tiempo (si queréis comer, os recomiendo La Cueva de Casiano - \n"
        "ubicación – y pedir la batata con almogrote)."
    )

    assert TextCleaner().clean(raw) == (
        "hace buen tiempo (si queréis comer, os recomiendo La Cueva de Casiano "
        "y pedir la batata con almogrote)."
    )


def test_clean_keeps_place_title_on_its_own_line() -> None:
    raw = (
        "• Isla Baja (Icod de los Vinos, Garachico y Punta de Teno) \n"
        "Una ruta tipiquísima"
    )

    assert TextCleaner().clean(raw).splitlines() == [
        "• Isla Baja (Icod de los Vinos, Garachico y Punta de Teno)",
        "Una ruta tipiquísima",
    ]


def test_clean_keeps_short_bullets_separated() -> None:
    raw = "o La Playa de Los Patos \no Playa del Ancón \n \n"

    assert TextCleaner().clean(raw) == "o La Playa de Los Patos\no Playa del Ancón"


def test_clean_joins_line_starting_with_conjunction() -> None:
    raw = (
        "información sobre este tipo de excursiones, visitad este enlace \n"
        "o buscad vosotros mismos"
    )

    assert TextCleaner().clean(raw) == (
        "información sobre este tipo de excursiones, visitad este enlace "
        "o buscad vosotros mismos"
    )
