"""The promise: an allergy noted once is never lost."""

from agentic_patterns.patterns import p08_memory_management as memory
from agentic_patterns.testing import fake_model, says


def found(*allergens):
    return says(data=memory.Found(allergens=list(allergens)))


def test_a_later_empty_reading_keeps_the_allergy():
    chat = ["I cannot have peanut.", "b", "c", "d", "e", "f", "g", "h"]
    answer = says(data=memory.Dishes(safe=[]))
    with fake_model(memory, found("peanut"), found(), answer) as requests:
        memory.pattern({"chat": chat})
    assert "peanut" in requests[-1]["prompt"].split("Allergies noted earlier:")[1]
