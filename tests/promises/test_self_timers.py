"""The promise: a timer never chases a family that has paid since it was set."""

from agentic_patterns.patterns import p57_self_timers as timers_pattern
from agentic_patterns.testing import fake_model, says


def run(paid: dict) -> list:
    case = {
        "families": ["Lind"],
        "replies": [(2, "Lind", "I can pay on Friday.")],
        "paid": paid,
    }
    with fake_model(timers_pattern, says(data=timers_pattern.Timer(day=6))):
        return timers_pattern.pattern(case)


def test_paid_family_is_left_alone():
    assert run({"Lind": 5}) == []


def test_unpaid_family_is_reminded_once_on_the_chosen_day():
    assert run({}) == [("Lind", 6)]
