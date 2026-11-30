"""The promise: listed personal details never leave your machine."""

from agentic_patterns.patterns import p33_anonymization as flats
from agentic_patterns.testing import fake_model, says


def test_names_phones_and_emails_are_not_sent():
    case = flats.CASES[0]
    with fake_model(flats, says("[NAME_3] has no boiler.")) as requests:
        made = flats.pattern(case)
    for detail in case["private"]:
        assert detail not in requests[0]["prompt"]
    assert "[NAME_" not in made["summary"]


def test_a_name_that_is_not_in_the_register_still_leaks():
    safe, _ = flats.scrub("Dorian Blake was locked out.", flats.TENANTS)
    assert "Dorian Blake" in safe
