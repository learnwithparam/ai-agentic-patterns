"""A learner with a wrong setup gets one clear line, and no other project's settings."""

from pathlib import Path

import litellm
import pytest

from agentic_patterns import llm


def test_settings_come_from_this_folder_only():
    assert llm.SETTINGS.parent == Path(__file__).resolve().parents[1]


def test_haiku_comes_from_whichever_key_is_set(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setenv("OPENROUTER_API_KEY", "x")
    assert llm.default_model() == llm.ROUTED_HAIKU
    monkeypatch.setenv("ANTHROPIC_API_KEY", "x")
    assert llm.default_model() == llm.HAIKU


def test_a_model_the_provider_refuses_is_a_setup_error(monkeypatch):
    def refuse(**request):
        raise litellm.NotFoundError("no such model", model="old/model", llm_provider="old")

    monkeypatch.setattr(litellm, "completion", refuse)
    with pytest.raises(llm.SetupError, match="old/model"):
        llm.chat("hello", model="old/model")
