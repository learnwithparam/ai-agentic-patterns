"""The promise: the catalogue is never searched with nothing."""

from agentic_patterns.patterns import p29_query_rewriter as rewriter
from agentic_patterns.testing import fake_model, says


def test_empty_rewrite_falls_back_to_the_reader_words():
    empty = says(data=rewriter.Search(words="the book"))
    with fake_model(rewriter, empty):
        title = rewriter.pattern({"chat": ["Night Sky Notes please"]})
    assert title == "Night Sky Notes"
