"""The promise: a price counts only when the partner's task has finished."""

from agentic_patterns.patterns import p62_a2a_protocol as freight
from agentic_patterns.testing import fake_model, says


def load():
    return freight.Load(origin="Porto", destination="Lyon", pallets=6, kg=3900)


def test_a_working_note_is_never_taken_as_the_price():
    case = freight.CASES[0]
    with fake_model(freight, says(data=load())):
        assert freight.pattern(case) == case["price"]


def test_a_question_from_the_partner_is_answered():
    case = freight.CASES[1]
    with fake_model(freight, says(data=load()), says("yes")):
        assert freight.pattern(case) == case["price"]


def test_a_rejected_task_gives_no_price():
    with fake_model(freight, says(data=load())):
        assert freight.pattern(freight.CASES[2]) == 0
