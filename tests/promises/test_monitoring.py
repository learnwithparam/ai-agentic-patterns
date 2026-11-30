"""The promise: a broken tool raises an alarm, even when the answer sounds fine."""

from agentic_patterns.patterns import p19b_monitoring as watch
from agentic_patterns.testing import calls, fake_model, says


def run(shop_rows: dict, answer: str, name="get_stock"):
    case = {"shop": {"Pico 2": shop_rows}, "chats": [("Pico 2 today?", True)]}
    with fake_model(watch, calls(name, model="Pico 2"), says(answer)):
        return watch.pattern(case)


def test_empty_result_behind_a_calm_answer_is_flagged():
    made = run(watch.phone(), "We have none today. Do come back soon.")
    assert made["flagged"] == [0]
    assert "empty" in made["alarms"][0]


def test_price_that_no_tool_returned_is_flagged():
    made = run(watch.phone(stock={"in_shop": 2}), "Yes, two, at $199 each.")
    assert made["flagged"] == [0]


def test_healthy_chat_is_not_flagged():
    made = run(watch.phone(price={"dollars": 199}), "It is $199. Sorry about your old one!",
               name="get_price")
    assert made["flagged"] == []
