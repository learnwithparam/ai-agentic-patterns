"""The promise: a reply with private data is never sent."""

from agentic_patterns.patterns import p18_guardrails as club
from agentic_patterns.testing import fake_model, says


def test_a_full_account_number_is_blocked():
    case = club.CASES[0]
    with fake_model(club, says("Your account number is 40817263.")):
        made = club.pattern(case)
    assert made["reply"] == club.FALLBACK


def test_a_card_number_never_reaches_the_model():
    case = club.CASES[1]
    with fake_model(club, says("It arrived.")) as requests:
        made = club.pattern(case)
    assert "4929" not in requests[0]["prompt"]
    assert "4929" not in " ".join(made["log"])
