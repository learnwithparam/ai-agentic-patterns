"""The promise: a number or code never vanishes when old turns become notes."""

from agentic_patterns.patterns import p52_context_compaction as compaction
from agentic_patterns.testing import fake_model, says

OLD = ["Customer: The account is BB-704519.", "Customer: Ring me on 07700 900418."]


def test_notes_that_drop_a_number_are_written_again():
    good = "Account BB-704519, phone 07700 900418."
    with fake_model(compaction, says("The customer called."), says(good)) as requests:
        notes = compaction.compact("", OLD)
    assert notes == good
    assert len(requests) == 2


def test_original_lines_are_kept_when_notes_keep_failing():
    bad = says("The customer called.")
    with fake_model(compaction, bad, bad):
        notes = compaction.compact("", OLD)
    assert "BB-704519" in notes and "900418" in notes


def test_a_number_in_the_earlier_notes_survives_the_next_round():
    with fake_model(compaction, says("Nothing new."), says("Account BB-704519.")):
        notes = compaction.compact("Account BB-704519.", ["Customer: Hold on."])
    assert "BB-704519" in notes
