"""The promise: money over the limit waits for a person."""

import os

from agentic_patterns.patterns import p13_human_in_loop as park
from agentic_patterns.testing import calls, fake_model


def run(amount):
    os.environ["AUTO"] = "1"
    with fake_model(park, calls("pay_refund", amount=amount, reason="hot tub")):
        return park.pattern(park.CASES[0])


def test_a_large_refund_is_held():
    ledger = run(420)
    assert ledger["paid"] == []
    assert len(ledger["held"]) == 1


def test_a_small_refund_is_paid_at_once():
    assert len(run(60)["paid"]) == 1


def test_many_small_refunds_do_not_slip_past_the_limit():
    os.environ["AUTO"] = "1"
    small = [calls("pay_refund", amount=30, reason="night").tool_calls[0] for _ in range(7)]
    reply = calls("pay_refund", amount=30, reason="night")
    reply.tool_calls[:] = small
    with fake_model(park, reply):
        ledger = park.pattern(park.CASES[0])
    assert sum(row["amount"] for row in ledger["paid"]) == 90
