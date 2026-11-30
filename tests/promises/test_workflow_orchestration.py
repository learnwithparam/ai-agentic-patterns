"""The promise: a finished step is never run twice, even when the job restarts."""

from agentic_patterns.patterns import p24_workflow_orchestration as onboarding
from agentic_patterns.testing import fake_model, says


def test_restart_does_not_repeat_finished_steps():
    case = {"tenant": "Dana", "flat": "4B", "outages": ("register utilities",)}
    with fake_model(onboarding, says("Welcome.")):
        made = onboarding.pattern(case)
    assert made["log"] == onboarding.STEPS


def test_without_a_journal_the_deposit_is_taken_twice():
    case = {"tenant": "Dana", "flat": "4B", "outages": ("register utilities",)}
    with fake_model(onboarding, says("Welcome.")):
        made = onboarding.naive(case)
    assert made["log"].count("take deposit") == 2
