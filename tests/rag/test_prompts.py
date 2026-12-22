"""Tests del prompt que recibe el modelo."""

from tenerife_assistant.domain.models import Chunk, RetrievedChunk
from tenerife_assistant.rag.prompts import build_prompt


def test_build_prompt_includes_question_and_chunks_with_their_source():
    chunks = [
        Chunk("orotava-1", "Pueblo bonito.", "ZONA NORTE", "La Orotava", (8, 9)),
        Chunk("masca-1", "Tiene un barranco.", "ZONA SUR", "Masca", (22,)),
    ]

    prompt = build_prompt("¿Qué visito?", [RetrievedChunk(c, 0.5) for c in chunks])

    assert "[La Orotava, pág. 8, 9]\nPueblo bonito." in prompt
    assert "[Masca, pág. 22]\nTiene un barranco." in prompt
    assert prompt.endswith("¿Qué visito?")
