"""Cuenta los tokens de un texto dado."""

import tiktoken


class TokenCounter:
    """Cuenta los tokens de un texto dado."""

    def __init__(self, model: str) -> None:

        try:
            self._encoding = tiktoken.encoding_for_model(model)
        except KeyError:
            self._encoding = tiktoken.get_encoding("o200k_base")

    def count_tokens(self, text: str) -> int:
        """Cuenta los tokens de un texto."""
        return len(self._encoding.encode(text))
