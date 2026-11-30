"""The promise: no sheet line that covers the question means no answer."""

from agentic_patterns.patterns import p46_reflexive_metacognitive as garden


def judged(quote, *subjects):
    return garden.Judged(needs="a fact", subjects=list(subjects), quote=quote, answer="Sure.")


def test_a_quote_that_is_not_on_the_sheet_is_refused():
    assert not garden.allowed(judged("Rosemary is safe.", "rosemary"))


def test_a_real_line_about_another_animal_is_refused():
    assert not garden.allowed(judged("Lilies sold here are toxic to cats.", "lily", "dog"))


def test_a_real_line_that_covers_the_question_answers_it():
    assert garden.allowed(judged("Roses are pruned in late winter.", "roses"))
