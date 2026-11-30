"""The promise: after a restart, a saved photo is never sent to the model again."""

from agentic_patterns.patterns import p55_long_running_harness as harness
from agentic_patterns.testing import fake_model, says

CASE = {"photos": {"a": "Boats, 1928.", "b": "Chapel, 1947.", "c": "Mill, 1961."},
        "power_cuts": [2]}


def record():
    return says(data=harness.Record(year=1928, place="quay", subject="work"))


def test_saved_photos_are_skipped_after_a_power_cut():
    # Four calls: one photo is lost to the cut and paid for again. No other is.
    with fake_model(harness, record(), record(), record(), record()) as requests:
        made = harness.pattern(CASE)
    assert len(requests) == 4
    assert made["photos sent"] == "a b b c"
    assert harness.measure(CASE, made) == 1


def test_only_unsaved_photos_remain():
    assert harness.remaining(CASE["photos"], {"a": {}}) == ["b", "c"]
