"""A learner with a wrong setup gets one clear line, and no other project's settings."""

from pathlib import Path
from types import SimpleNamespace

import litellm
import pytest

from agentic_patterns import llm, runner


def test_settings_come_from_this_folder_only():
    assert llm.SETTINGS.parent == Path(__file__).resolve().parents[1]


def test_a_model_the_provider_refuses_is_a_setup_error(monkeypatch):
    def refuse(**request):
        raise litellm.NotFoundError("no such model", model="old/model", llm_provider="old")

    monkeypatch.setattr(litellm, "completion", refuse)
    with pytest.raises(llm.SetupError, match="old/model"):
        llm.chat("hello", model="old/model")


def test_a_tool_may_have_a_parameter_called_name():
    made = llm.tool("find", "Find a person.", name={"type": "string"})
    assert made["function"]["parameters"]["required"] == ["name"]


def test_a_cache_write_costs_more_and_a_cache_read_costs_less(monkeypatch):
    def cost(read: int, written: int) -> float:
        monkeypatch.setattr(llm, "METER", llm.Usage())
        details = SimpleNamespace(cached_tokens=read)
        usage = SimpleNamespace(
            prompt_tokens=1_000_000,
            completion_tokens=0,
            prompt_tokens_details=details,
            cache_creation_input_tokens=written,
        )
        llm._count(usage, llm.HAIKU)
        return llm.METER.cost_usd

    plain = cost(0, 0)
    assert cost(0, 1_000_000) == pytest.approx(plain * 1.25)
    assert cost(1_000_000, 0) == pytest.approx(plain * 0.1)


def test_a_pattern_that_asks_for_repeats_runs_every_case_that_often(monkeypatch, tmp_path):
    ran = []

    def one_run(module, mode, case):
        ran.append((mode, case))
        return runner.Result(measure=1, outcome=None, usage=llm.Usage())

    module = SimpleNamespace(MEASURE="m", BETTER="higher", CASES=["a", "b"], REPEATS=3)
    monkeypatch.setattr(runner, "run", one_run)
    monkeypatch.setattr(runner, "load", lambda entry: module)
    monkeypatch.setattr(runner, "input_hash", lambda entry: "x")
    monkeypatch.setattr(runner, "run_path", lambda entry: tmp_path / "run.json")
    saved = runner.record(SimpleNamespace(slug="s"))
    assert (saved["repeats"], saved["naive"]["value"], len(ran)) == (3, 6, 12)
