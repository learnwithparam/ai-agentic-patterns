"""The promise: a worse rewrite never replaces a better draft."""

from agentic_patterns.patterns import p44_rlhf as optician
from agentic_patterns.testing import fake_model, says

PATIENT = optician.CASES[0]["patients"][0]
GOOD = f"Margaret, your eye test is Tue 14 May. Book: {optician.PHONE}. Reply STOP to opt out."


def test_the_better_draft_is_kept():
    assert optician.keep_best(GOOD, "Come in!", PATIENT) == GOOD


def test_feedback_from_code_goes_into_the_next_try():
    case = {"patients": [PATIENT]}
    with fake_model(optician, says("Come in!"), says(GOOD)) as requests:
        sent = optician.pattern(case)
    assert sent == [GOOD]
    assert "booking phone missing" in requests[1]["prompt"]
