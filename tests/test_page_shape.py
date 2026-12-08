"""The page checks fail a lesson that loses a part, a step line or a glossary link."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import glossary  # noqa: E402
import page_shape  # noqa: E402

from agentic_patterns.roadmap import find  # noqa: E402

ENTRY = find("prompt-chaining")
PAGE = (ROOT / "docs" / "patterns" / "prompt-chaining.md").read_text()


def test_the_real_page_passes():
    assert page_shape.page_problems(ENTRY, PAGE) == []


def test_a_page_missing_any_part_fails():
    for heading in page_shape.SHAPE:
        broken = PAGE.replace(f"\n{heading}\n", "\n")
        assert page_shape.page_problems(ENTRY, broken), f"{heading} may go missing"


def test_a_page_missing_a_line_of_a_part_fails():
    for line in ("**The problem:**", "**Your goal:**", "**Question:**", "**Answer:**", "**Next:**"):
        assert page_shape.page_problems(ENTRY, PAGE.replace(line, "")), line
    no_fix = re.sub(r"^\*\*Fix if stuck:\*\*.*\n", "", PAGE, count=1, flags=re.M)
    assert page_shape.page_problems(ENTRY, no_fix)
    no_expect = re.sub(r"^Expect:.*\n", "", PAGE, count=1, flags=re.M)
    assert page_shape.page_problems(ENTRY, no_expect)


def test_a_glossary_word_used_but_not_linked_fails():
    words = {"c-gate": "Gate", "c-token": "Token"}
    assert glossary.unlinked("A gate stops it.\n", words) == ["c-gate"]
    linked = "A [gate](../glossary.md#c-gate) stops it.\n"
    assert glossary.unlinked(linked, words) == []
    assert glossary.unlinked("```\ngate\n```\n# Gate\n", words) == []
