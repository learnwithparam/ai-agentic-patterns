"""The promise: a bad tool call becomes an error the model can read, not a crash."""

from agentic_patterns.patterns import p05_tool_calling as courier
from agentic_patterns.testing import calls, fake_model, says


def test_wrong_argument_goes_back_to_the_model():
    replies = calls("find_parcel", number="PX-4001"), says("ANSWER: 0")
    with fake_model(courier, *replies) as requests:
        answer = courier.ask_courier("Where is PX-4001?")
    assert answer == "ANSWER: 0"
    assert "bad arguments" in str(requests[1]["messages"])


def test_tool_that_does_not_exist_is_refused():
    replies = calls("delete_parcel", parcel_id="PX-4001"), says("ANSWER: 0")
    with fake_model(courier, *replies) as requests:
        courier.ask_courier("Remove PX-4001.")
    assert "no tool called" in str(requests[1]["messages"])
