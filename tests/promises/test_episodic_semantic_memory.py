"""The promise: an old note read late never replaces a newer fact."""

from agentic_patterns.patterns import p37_episodic_semantic_memory as pet
from agentic_patterns.testing import fake_model, says


def sorted_as(date, value):
    fact = pet.Fact(note_date=date, name="food", value=value)
    return says(data=pet.Sorted(facts=[fact], events=[]))


def test_late_old_note_does_not_win():
    notes = [("2025-12-05", "x")] * 10
    replies = [sorted_as("2025-12-05", "Ocean Mix"), sorted_as("2025-01-10", "Oat Crunch")]
    with fake_model(pet, *replies, says("Ocean Mix")) as requests:
        pet.pattern({"notes": notes, "questions": [("Food?", "ocean")]})
    assert "Ocean Mix" in requests[-1]["prompt"]
    assert "Oat Crunch" not in requests[-1]["prompt"]
