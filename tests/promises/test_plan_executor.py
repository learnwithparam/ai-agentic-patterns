"""The promise: a plan with an action that does not exist never starts."""

from agentic_patterns.patterns import p32_plan_executor as room
from agentic_patterns.testing import fake_model, says


def plan(*actions):
    return says(data=room.Plan(steps=[room.Step(action=a, value="9") for a in actions]))


def test_unknown_action_is_caught_before_anything_runs():
    with fake_model(room, plan("set_chairs", "paint_walls"), plan("set_chairs")) as requests:
        steps = room.checked_plan("Get ready.")
    assert [step.action for step in steps] == ["set_chairs"]
    assert "paint_walls" in requests[1]["prompt"]


def test_executor_stops_at_the_first_failure():
    here = room.Room({"broken": "projector"})
    steps = [room.Step(action="connect_screen", value="projector"),
             room.Step(action="set_chairs", value="9")]
    assert room.run_plan(here, steps)
    assert "set_chairs" not in here.ready
