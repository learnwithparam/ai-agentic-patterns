"""The promise: a repeated search is refused, so the loop cannot spin."""

from agentic_patterns.patterns import p23_agentic_rag as rag
from agentic_patterns.testing import calls, fake_model, says


def test_repeat_search_is_refused():
    again = calls("search", query="Coldspring 40")
    with fake_model(rag, again, again, says("7 years.")) as requests:
        rag.pattern(rag.CASES[0])
    results = [m["content"] for m in requests[-1]["messages"] if m["role"] == "tool"]
    assert results[1].startswith("No more searches")


def test_search_budget_runs_out():
    seen = {str(number) for number in range(rag.MAX_SEARCHES)}
    assert not rag.may_search("one more", seen)
