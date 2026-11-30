"""The promise: no report goes out while most of the fall is unexplained."""

from agentic_patterns.patterns import p21_exploration_discovery as cafe
from agentic_patterns.testing import calls, fake_model, says

CASE = {"books": {"overtime": ("staff", -100.0, -300.0), "tea": ("sales", 50.0, 50.0)}}


def test_early_report_is_held_back():
    replies = says("It is the tea."), calls("lines", area="staff"), says("It is overtime.")
    with fake_model(cafe, *replies):
        report = cafe.pattern(CASE)
    assert report == "It is overtime."


def test_looking_in_the_wrong_area_explains_nothing():
    assert cafe.explained_share(CASE, ["sales"]) == 0
    assert cafe.explained_share(CASE, ["staff"]) == 1


def test_a_report_never_goes_out_unexplained():
    with fake_model(cafe, *[says("It is the tea.")] * cafe.TURNS):
        assert cafe.pattern(CASE) == cafe.HELD
