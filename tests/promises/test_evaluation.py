"""The promise: a prompt that scores worse on the gold set is not shipped."""

from agentic_patterns.patterns import p19a_evaluation as wash
from agentic_patterns.testing import fake_model, says


def answers(labelled, right=True):
    tags = [wanted if right else ["staff"] for _, wanted in labelled]
    return says(data=wash.Tags(tags=tags))


def run(new_is_right):
    replies = answers(wash.GOLD), answers(wash.GOLD, new_is_right), answers(wash.LIVE)
    with fake_model(wash, *replies):
        return wash.pattern(wash.CASES[0])


def test_a_worse_prompt_is_held_back():
    assert run(new_is_right=False)["shipped"] == "old"


def test_an_equal_prompt_is_shipped():
    assert run(new_is_right=True)["shipped"] == "new"
