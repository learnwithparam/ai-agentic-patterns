"""The promise: a tool that was never loaded cannot run."""

from agentic_patterns.patterns import p50_tool_search as city
from agentic_patterns.testing import calls, fake_model, says


def test_unloaded_tool_does_not_run():
    guess = calls("report_pothole", address="1 Elm Road", details="hole")
    with fake_model(city, guess, says("ok")):
        made = city.pattern(city.CASES[0])
    assert made["action"] is None


def test_loaded_tool_runs():
    look = calls("find_tools", query="street light out")
    act = calls("report_streetlight", address="14 Birch Road", details="dark")
    with fake_model(city, look, act):
        made = city.pattern(city.CASES[0])
    assert made["action"] == "report_streetlight"
