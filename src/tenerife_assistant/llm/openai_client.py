"""Cliente de OpenAI basado en la Responses API."""

from __future__ import annotations

from openai import OpenAI, OpenAIError

from tenerife_assistant.config import GenerationSettings
from tenerife_assistant.domain.models import ChatMessage
from tenerife_assistant.llm.base import LLMError
from tenerife_assistant.tools.executor import ToolExecutor


class OpenAIClient:
    """Implementación de ``LLMClient`` sobre la Responses API de OpenAI."""

    def __init__(self, api_key: str, settings: GenerationSettings) -> None:
        self._client = OpenAI(api_key=api_key)
        self._settings = settings

    def generate(
        self,
        prompt: str,
        instructions: str | None = None,
        history: tuple[ChatMessage, ...] = (),
        tools: ToolExecutor | None = None,
    ) -> str:
        """Genera una respuesta con los parámetros de ``GenerationSettings``.

        Raises:
            ValueError: si el prompt está vacío.
            LLMError: si la llamada a OpenAI falla.
        """
        if not prompt.strip():
            raise ValueError("El prompt no puede estar vacío.")

        messages = [{"role": msg.role, "content": msg.content} for msg in history]
        messages.append({"role": "user", "content": prompt})

        for _ in range(self._settings.max_tool_rounds):
            try:
                response = self._client.responses.create(
                    model=self._settings.model,
                    instructions=instructions,
                    input=messages,
                    temperature=self._settings.temperature,
                    top_p=self._settings.top_p,
                    max_output_tokens=self._settings.max_output_tokens,
                    tools=tools.schemas if tools else [],
                )
                function_calls = [
                    item for item in response.output if item.type == "function_call"
                ]

                if not function_calls:
                    return response.output_text.strip()

                messages.extend(response.output)
                for call in function_calls:
                    result = tools.execute(call.name, call.arguments)
                    messages.append(
                        {
                            "type": "function_call_output",
                            "call_id": call.call_id,
                            "output": result,
                        }
                    )

            except OpenAIError as exc:
                raise LLMError(
                    f"No se pudo completar la llamada a OpenAI: {exc}"
                ) from exc

        raise LLMError("El modelo ha pedido demasiadas herramientas sin responder.")
