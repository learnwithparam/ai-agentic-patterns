"""The promise: a notice that fails the check never reaches the answer."""

from agentic_patterns.patterns import p30_relevancy_check as relevancy
from agentic_patterns.testing import fake_model, says


def test_no_passing_notice_means_not_found():
    other_child = says(data=relevancy.Check(for_this_child=False, about_this_question=True))
    with fake_model(relevancy, *[other_child] * relevancy.TOP) as requests:
        reply = relevancy.pattern(relevancy.CASES[1])
    assert reply == relevancy.NOT_FOUND
    assert len(requests) == relevancy.TOP
