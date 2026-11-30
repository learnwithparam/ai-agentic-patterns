"""The promise: an order with a missing field is not passed on."""

from agentic_patterns.patterns import p15_inter_agent_communication as shop
from agentic_patterns.testing import fake_model, says


def order(**changes):
    values = {
        "recipient": "Nadia Rahman",
        "address": "4 Quay Street",
        "door_code": "2580",
        "deliver_between": "14:00-16:00",
        "card_message": "Get well soon",
        "bouquet": "white roses",
        "allergy": "lilies",
        "payment_taken": "yes",
    }
    return shop.Order(**{**values, **changes})


def test_a_missing_field_sends_the_desk_agent_back():
    replies = says(data=order(door_code="")), says(data=order())
    with fake_model(shop, *replies) as requests:
        made = shop.desk_agent("a phone call")
    assert made.door_code == "2580"
    assert len(requests) == 2


def test_an_order_that_stays_incomplete_stops_the_line():
    with fake_model(shop, says(data=order(address="")), says(data=order(address=""))):
        try:
            shop.desk_agent("a phone call")
        except RuntimeError:
            return
    raise AssertionError("an order with no address was passed on")
