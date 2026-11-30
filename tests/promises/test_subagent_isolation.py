"""The promise: only a short record comes back from a helper to the lead agent."""

from agentic_patterns.patterns import p53_subagent_isolation as isolation
from agentic_patterns.testing import fake_model, says

LONG = "Remember to label every box. " * 50


def report():
    return isolation.Report(working="340 + 60 + 16", total=703.2, note=LONG)


def test_the_working_stays_with_the_helper_and_the_note_is_cut():
    with fake_model(isolation, says(data=report())):
        record = isolation.helper("a flat", "Swift Haul")
    assert set(record) == {"full_price_pounds", "note"}
    assert len(record["note"]) <= isolation.NOTE_LIMIT


def test_each_helper_sees_one_quote_only():
    with fake_model(isolation, says(data=report())) as requests:
        isolation.helper("a flat", "CityLift")
    prompt = requests[0]["prompt"]
    assert "CityLift" in prompt
    assert "Swift Haul" not in prompt and "Old Oak" not in prompt
    assert requests[0].get("messages") is None
