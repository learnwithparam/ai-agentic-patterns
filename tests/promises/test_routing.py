"""The promise: a message never goes to a desk that does not exist."""

from agentic_patterns.patterns import p02_routing as routing
from agentic_patterns.testing import fake_model, says


def test_unknown_desk_goes_to_a_person():
    with fake_model(routing, says(data=routing.Pick(desk="legal"))) as requests:
        made = routing.pattern({"message": "Can I sue you?"})
    assert made["desk"] == "staff"
    assert len(requests) == 1


def test_known_desk_loads_only_its_own_rules():
    replies = says(data=routing.Pick(desk="Billing")), says("Sorry about that.")
    with fake_model(routing, *replies) as requests:
        routing.pattern({"message": "You charged me twice."})
    assert "BILLING DESK RULES" in requests[1]["prompt"]
    assert "CLASSES DESK RULES" not in requests[1]["prompt"]
