"""The promise: a letter with a wrong figure is never sent."""

from agentic_patterns.patterns import p01_prompt_chaining as chain
from agentic_patterns.testing import fake_model, says


def quote():
    case = chain.CASES[0]
    lines = [chain.Line(item=item, quantity=count) for item, count in case["wants"]]
    return chain.price(chain.Order(lines=lines, days=case["days"]))


def good_letter(figures) -> str:
    return " ".join(chain.money(figures[name]) for name in chain.FIGURES)


def test_wrong_figure_is_rewritten_before_it_leaves():
    figures = quote()
    wrong = good_letter({**figures, "total": figures["total"] + 10})
    with fake_model(chain, says(wrong), says(good_letter(figures))) as requests:
        letter = chain.write_letter(figures)
    assert chain.money(figures["total"]) in letter
    assert len(requests) == 2


def test_letter_that_never_matches_is_not_sent():
    with fake_model(chain, says("Total: a lot."), says("Total: still a lot.")):
        try:
            chain.write_letter(quote())
        except RuntimeError:
            return
    raise AssertionError("a letter with no figures was sent")
