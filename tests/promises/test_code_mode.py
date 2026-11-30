"""The promise: the script only asks, and code refuses sends the rule does not allow."""

from agentic_patterns.patterns import p51_code_mode as shop
from agentic_patterns.testing import fake_model, says


def invoice(**changes):
    return {"customer": "Ace Cafe", "amount": 90, "days_late": 20, "disputed": False} | changes


CASE = {
    "on_hold": ["Cobb Gym"],
    "invoices": {
        "fine": invoice(),
        "disputed": invoice(disputed=True),
        "held": invoice(customer="Cobb Gym"),
        "early": invoice(days_late=14),
        "small": invoice(amount=49),
        "old": invoice(days_late=31),
    },
}


def test_only_what_the_rule_allows_is_sent():
    asked = ["fine", "fine", "disputed", "held", "early", "small", "INV-999"]
    lines = [f"send_reminder({key!r}, 'friendly')" for key in asked]
    lines.append("send_reminder('old', 'friendly')")
    with fake_model(shop, says(data=shop.Script(code="\n".join(lines)))):
        made = shop.pattern(CASE)
    assert made["sends"] == [["fine", "friendly"]]
