"""The promise: the script only asks, and code refuses sends that must not happen."""

from agentic_patterns.patterns import p51_code_mode as shop
from agentic_patterns.testing import fake_model, says


def test_disputed_repeat_and_unknown_sends_are_dropped():
    case = shop.CASES[0]
    disputed = next(k for k, v in case["invoices"].items() if v["disputed"])
    fine = next(k for k, v in case["invoices"].items() if not v["disputed"])
    code = "\n".join(
        f"send_reminder({key!r}, 'firm')" for key in (disputed, fine, fine, "INV-999")
    )
    with fake_model(shop, says(data=shop.Script(code=code))):
        made = shop.pattern(case)
    assert made["sends"] == [[fine, "firm"]]
