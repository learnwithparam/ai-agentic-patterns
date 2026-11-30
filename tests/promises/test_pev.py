"""The promise: an 'ok' with no change in the records is not counted as done."""

from agentic_patterns.patterns import p35_pev as gym_move


def test_silent_failure_is_tried_again():
    gym = gym_move.Gym(("move_credits",))
    assert gym_move.do_and_check(gym, "move_credits")
    assert "credits at new branch" in gym.read()


def test_step_that_never_takes_effect_is_not_done():
    gym = gym_move.Gym(("move_credits",) * gym_move.TRIES)
    assert not gym_move.do_and_check(gym, "move_credits")
