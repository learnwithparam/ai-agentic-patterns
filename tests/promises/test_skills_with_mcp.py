"""The promise: a tool from a skill that is not loaded cannot run."""

from agentic_patterns.patterns import p48_skills_with_mcp as desk
from agentic_patterns.testing import calls, fake_model, says


def test_tool_from_another_skill_does_not_run():
    pick = says(data=desk.Pick(skill="courts"))
    refund = calls("refund_item", who="m1", what="bag")
    with fake_model(desk, pick, refund, says("done")) as requests:
        made = desk.pattern({"request": "Book court 3."})
    assert made["actions"] == []
    offered = [tool["function"]["name"] for tool in requests[1]["tools"]]
    assert "book_court" in offered
    assert "refund_item" not in offered
