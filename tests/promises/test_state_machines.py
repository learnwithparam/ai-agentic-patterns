"""The promise: only a listed event from the right person moves the car."""

from agentic_patterns.patterns import p26_state_machines as garage
from agentic_patterns.testing import fake_model, says


def test_customer_cannot_confirm_their_own_payment():
    state = garage.next_state("awaiting payment", "payment_received", "customer")
    assert state == "awaiting payment"


def test_event_out_of_order_changes_nothing():
    with fake_model(garage, says(data=garage.Heard(event="payment_received"))):
        history = garage.pattern({"messages": [("office", "Paid in advance.")]})
    assert history == ["booked in"]


def test_listed_event_moves_the_car():
    assert garage.next_state("booked in", "inspection_started", "mechanic") == "diagnosing"
