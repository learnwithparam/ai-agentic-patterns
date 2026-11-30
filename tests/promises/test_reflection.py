"""The promise: a rule the review failed or skipped is sent back to be fixed."""

from agentic_patterns.patterns import p04_reflection as reflection
from agentic_patterns.testing import fake_model, says

CASE = reflection.CASES[0]


def review(failed: int | None = None):
    verdicts = [
        reflection.Verdict(rule=n, evidence="seen", passed=n != failed)
        for n in range(1, len(reflection.RULES) + 1)
    ]
    return says(data=reflection.Review(verdicts=verdicts))


def test_failed_rule_gets_a_rewrite():
    with fake_model(reflection, says("draft"), review(2), says("better"), review()) as requests:
        ad = reflection.pattern(CASE)
    assert ad == "better"
    assert "Rule 2" in requests[2]["prompt"]


def test_skipped_rule_is_not_a_pass():
    found = reflection.to_fix(reflection.Review(verdicts=[]))
    assert len(found) == len(reflection.RULES)
