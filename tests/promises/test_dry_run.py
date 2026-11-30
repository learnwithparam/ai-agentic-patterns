"""The promise: a paid or active member is never removed."""

import os

from agentic_patterns.patterns import p43_dry_run as club
from agentic_patterns.testing import fake_model, says


def test_rows_that_break_a_rule_are_not_removed():
    os.environ["AUTO"] = "1"
    case = club.CASES[0]
    everyone = [member["row"] for member in case["members"]]
    with fake_model(club, says(data=club.Plan(remove=everyone))):
        made = club.pattern(case)
    assert made["removed"] == case["may_remove"]


def test_the_preview_changes_nothing():
    members = club.CASES[0]["members"]
    before = len(members)
    safe, flagged = club.preview(members, [1, 2, 99])
    assert safe == [2]
    assert [row for row, _ in flagged] == [1, 99]
    assert len(members) == before
