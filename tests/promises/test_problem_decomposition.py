"""The promise: a part with no answer is never counted as zero."""

from agentic_patterns.patterns import p17c_problem_decomposition as catering
from agentic_patterns.testing import fake_model, says


def test_part_without_an_answer_line_is_asked_again():
    replies = says("the food is large"), says("ANSWER: 420")
    with fake_model(catering, *replies) as requests:
        cost = catering.solve("10 adults", "food")
    assert cost == 420
    assert len(requests) == 2


def test_each_question_carries_only_its_own_rule():
    with fake_model(catering, says("ANSWER: 1")) as requests:
        catering.solve("10 adults", "food")
    assert "FOOD:" in requests[0]["prompt"]
    assert "DELIVERY:" not in requests[0]["prompt"]
