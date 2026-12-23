"""Cliente de OpenAI basado en la Responses API."""

from __future__ import annotations

from openai import OpenAI, OpenAIError

from tenerife_assistant.config import GenerationSettings
from tenerife_assistant.domain.models import ChatMessage
from tenerife_assistant.llm.base import LLMError


class OpenAIClient:
    """Implementación de ``LLMClient`` sobre la Responses API de OpenAI."""

    def __init__(self, api_key: str, settings: GenerationSettings) -> None:
        self._client = OpenAI(api_key=api_key)
        self._settings = settings

    def generate(
            self,
            prompt: str,
            instructions: str | None = None,
            history: tuple[ChatMessage, ...] = ()) -> str:
        """Genera una respuesta con los parámetros de ``GenerationSettings``.

        Raises:
            ValueError: si el prompt está vacío.
            LLMError: si la llamada a OpenAI falla.
        """
        if not prompt.strip():
            raise ValueError("El prompt no puede estar vacío.")

        try:
            response = self._client.responses.create(
                model=self._settings.model,
                instructions=instructions,
                input=[{"role": msg.role, "content": msg.content} for msg in history]
                    + [{"role": "user", "content": prompt}],
                temperature=self._settings.temperature,
                top_p=self._settings.top_p,
                max_output_tokens=self._settings.max_output_tokens,
            )
        except OpenAIError as exc:
            raise LLMError(f"No se pudo completar la llamada a OpenAI: {exc}") from exc

        return response.output_text
