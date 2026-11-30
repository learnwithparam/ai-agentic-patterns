"""The promise: a branch that breaks a rule loses to one that does not."""

from agentic_patterns.patterns import p38_tree_of_thoughts as seating
from agentic_patterns.testing import fake_model, says

CASE = {"guests": list("ABCDEFGH"), "apart": [("A", "B")], "together": []}


def choices(*tables):
    return says(data=seating.Tables(tables=[seating.Table(guests=list(t)) for t in tables]))


def test_clean_branch_is_kept():
    with fake_model(seating, choices("ABCD", "ACDE")):
        plan = seating.pattern(CASE)
    assert plan[0] == list("ACDE")
    assert seating.measure(CASE, plan) == 0


def test_branch_with_a_stranger_is_dropped():
    with fake_model(seating, choices("ACDZ", "ACDE")):
        kept = seating.propose(CASE, [])
    assert kept == [list("ACDE")]


def test_no_usable_choice_asks_again_and_never_overfills_a_table():
    case = {"guests": list("ABCDEFGHIJKL"), "apart": [], "together": []}
    useless = [choices("ABZZ")] * seating.TRIES
    with fake_model(seating, choices("ABCD"), *useless) as requests:
        plan = seating.pattern(case)
    assert len(requests) == 1 + seating.TRIES
    assert plan == [list("ABCD")]
    assert all(len(table) <= seating.SIZE for table in plan)
