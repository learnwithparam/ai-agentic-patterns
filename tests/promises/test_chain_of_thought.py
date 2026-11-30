"""The promise: a number from the middle of the working is never quoted."""

from agentic_patterns.patterns import p17a_chain_of_thought as park
from agentic_patterns.testing import fake_model, says


def test_working_without_a_total_line_is_asked_again():
    replies = says("12 adults at 48 is 576"), says("576 less 10%\nTOTAL: 518.40")
    with fake_model(park, *replies) as requests:
        total = park.price_step_by_step("12 adults")
    assert total == 518.40
    assert len(requests) == 2


def test_no_total_line_means_no_price():
    with fake_model(park, says("about 500"), says("about 500")):
        try:
            park.price_step_by_step("12 adults")
        except RuntimeError:
            return
    raise AssertionError("a price was quoted with no total line")
