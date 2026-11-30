"""The promise: a typo in a correction never becomes a rule."""

from agentic_patterns.patterns import p09_learning_adaptation as learning
from agentic_patterns.testing import fake_model, says


def filed(category):
    return says(data=learning.Filing(category=category))


def test_unknown_category_is_not_shown_next_time():
    case = {"expenses": [("Taxi to a client", "travle"), ("Paper", "office running")]}
    with fake_model(learning, filed("travel"), filed("office running")) as requests:
        learning.pattern(case)
    assert "travle" not in requests[1]["prompt"]


def test_a_good_correction_is_shown_next_time():
    case = {"expenses": [("Coffee beans", "client care"), ("Tea", "client care")]}
    with fake_model(learning, filed("office running"), filed("client care")) as requests:
        learning.pattern(case)
    assert "Coffee beans: client care" in requests[1]["prompt"]
