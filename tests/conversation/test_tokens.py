"""Tests del recuento de tokens."""

import pytest

from tenerife_assistant.conversation.tokens import TokenCounter


@pytest.mark.parametrize("model", ["gpt-4.1-mini", "modelo-que-no-existe"])
def test_count_tokens(model):
    counter = TokenCounter(model)

    assert counter.count_tokens("") == 0
    assert counter.count_tokens("¿Qué ver en La Orotava?") == 8
