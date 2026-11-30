"""The promise: only real, free pitches reach the screen, with prices that code looked up."""

from agentic_patterns.patterns import p64_generative_ui as campsite
from agentic_patterns.testing import fake_model, says


def block(kind: str, pitch_id: str = "", text: str = ""):
    return campsite.Block(kind=kind, pitch_id=pitch_id, text=text)


def build(case: dict, *blocks) -> str:
    with fake_model(campsite, says(data=campsite.Screen(blocks=list(blocks)))):
        return campsite.pattern(case)


def test_a_taken_or_made_up_pitch_never_reaches_the_screen():
    page = build(campsite.CASES[0], block("pitch", "p1"), block("pitch", "p5"),
                 block("pitch", "p99"), block("pitch", "p3"))
    assert "book:p5" not in page and "p99" not in page
    assert campsite.measure(campsite.CASES[0], page) == 4


def test_words_from_the_customer_and_the_model_cannot_become_tags():
    case = campsite.CASES[2]
    page = build(case, block("note", text="<script>go()</script>"))
    assert "<script>" not in page and "<img" not in page


def test_the_checks_catch_a_bad_page():
    bad = ('<div data-pitch="p1">£9<button data-action="book:p5">Book</button></div>'
           '<script></script>')
    assert campsite.measure(campsite.CASES[0], bad) == 0
