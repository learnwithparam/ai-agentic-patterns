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


def test_the_last_rewrite_is_judged_and_a_worse_one_is_not_kept():
    two_wrong = says(data=reflection.Review(verdicts=[
        reflection.Verdict(rule=n, evidence="seen", passed=n not in (2, 3))
        for n in range(1, len(reflection.RULES) + 1)
    ]))
    script = (says("draft"), review(2), says("better"), review(2), says("worse"), two_wrong)
    with fake_model(reflection, *script) as requests:
        ad = reflection.pattern(CASE)
    assert len(requests) == len(script)
    assert ad == "better"
