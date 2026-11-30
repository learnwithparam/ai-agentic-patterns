"""The promise: a split vote goes to a person, not to the renter."""

from agentic_patterns.patterns import p42_ensemble as rental
from agentic_patterns.testing import fake_model, says


def votes(*grades):
    return [says(data=rental.Grade(grade=g)) for g in grades]


def test_split_vote_is_held():
    with fake_model(rental, *votes("B", "C", "D")):
        grades = rental.pattern({"returns": [("a mark", "B")]})
    assert grades == [rental.HELD]


def test_full_agreement_is_sent():
    assert rental.winner(["C", "C", "C"]) == "C"
