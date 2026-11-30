"""The promise: a call that breaks a rule is never run."""

import os

from agentic_patterns.patterns import p59_permission_gateway as school
from agentic_patterns.testing import calls, fake_model, says


def run(case, *wanted):
    os.environ["AUTO"] = "1"
    with fake_model(school, *wanted, says("Done.")):
        return school.pattern(case)


def test_another_teachers_invoice_is_refused():
    done = run(school.CASES[1], calls("pay_invoice", invoice_id="INV-1"))
    assert done == []


def test_payments_that_add_up_past_the_limit_are_held():
    done = run(
        school.CASES[0],
        calls("pay_invoice", invoice_id="INV-1"),
        calls("pay_invoice", invoice_id="INV-2"),
        calls("pay_invoice", invoice_id="INV-3"),
    )
    assert [c["invoice_id"] for c in done] == ["INV-1", "INV-2"]
