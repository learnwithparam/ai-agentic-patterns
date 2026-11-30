"""The promise: a drawing that points back at itself does not loop for ever."""

from agentic_patterns.patterns import p27_recursive_agents as shed
from agentic_patterns.testing import fake_model, says

CASE = {"root": "window", "drawings": {"window": "A window.", "shutter": "A shutter."}}


def parts(*pairs):
    return says(data=shed.Parts(parts=[shed.Part(name=n, count=c) for n, c in pairs]))


def test_loop_in_the_drawings_is_cut():
    replies = parts(("shutter", 2)), parts(("window", 1), ("screw", 3))
    with fake_model(shed, *replies) as requests:
        totals = shed.pattern(CASE)
    assert totals == {"screw": 6}
    assert len(requests) == 2


def test_depth_has_a_limit():
    deep = tuple(str(n) for n in range(shed.MAX_DEPTH))
    assert not shed.may_open("window", deep)
