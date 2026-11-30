"""The promise: a letter marked hard is passed up to the strong model."""

from agentic_patterns.llm import FAST, STRONG
from agentic_patterns.patterns import p16_resource_optimization as post
from agentic_patterns.testing import fake_model, says


def run(hard: bool, extra=()):
    first = post.FirstLook(desk="billing", urgency="later", hard=hard)
    case = {"letters": [("A letter.", ("claims", "today"))]}
    with fake_model(post, says(data=first), *extra) as requests:
        made = post.pattern(case)
    return made, requests


def test_hard_letter_goes_to_the_strong_model():
    better = post.Ticket(desk="claims", urgency="today")
    made, requests = run(True, [says(data=better)])
    assert [request["model"] for request in requests] == [FAST, STRONG]
    assert made["filed"] == [("claims", "today")]


def test_easy_letter_stays_with_the_small_model():
    _, requests = run(False)
    assert [request["model"] for request in requests] == [FAST]


def test_long_handbook_is_marked_for_the_cache():
    _, requests = run(False)
    assert requests[0]["system"][0]["cache_control"] == {"type": "ephemeral"}
