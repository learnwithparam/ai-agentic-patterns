"""The promise: shares that do not add up to the bills are never used."""

import json

from agentic_patterns.patterns import p28_code_execution as bills
from agentic_patterns.testing import fake_model, says


def script(shares):
    return says(data=bills.Script(code=f"print({json.dumps(json.dumps(shares))})"))


def test_wrong_total_is_sent_back():
    case = bills.CASES[0]
    right = {name: float(value) for name, value in bills.true_shares(case).items()}
    wrong = {**right, "Ana": right["Ana"] + 5}
    with fake_model(bills, script(wrong), script(right)) as requests:
        shares = bills.pattern(case)
    assert shares == right
    assert len(requests) == 2


def test_never_adding_up_stops():
    wrong = script(dict.fromkeys(bills.CASES[0]["days"], 1))
    with fake_model(bills, *[wrong] * bills.TRIES):
        try:
            bills.pattern(bills.CASES[0])
        except RuntimeError:
            return
    raise AssertionError("shares that do not add up were returned")
