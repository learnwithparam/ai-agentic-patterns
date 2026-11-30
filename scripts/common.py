"""What every gate shares: where things live and how to read a page."""

import re
from pathlib import Path

from agentic_patterns.roadmap import Pattern

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "docs" / "patterns"
GLOSSARY = ROOT / "docs" / "glossary.md"
RUNS = ROOT / "docs" / "runs"
PROMISES = ROOT / "tests" / "promises"
CODE = ROOT / "src" / "agentic_patterns"


def page_path(entry: Pattern) -> Path:
    return PAGES / f"{entry.slug}.md"


def test_path(entry: Pattern) -> Path:
    return PROMISES / f"test_{entry.slug.replace('-', '_')}.py"


def code_path(entry: Pattern) -> Path:
    return CODE / "patterns" / f"{entry.module}.py"


def name(path: Path) -> str:
    return str(path.relative_to(ROOT))


def learner_pages(entries: list[Pattern]) -> list[Path]:
    """Markdown a learner reads. AGENTS.md is for authors, so it is left out."""
    pages = [ROOT / "README.md", GLOSSARY, *(page_path(e) for e in entries)]
    return [p for p in pages if p.exists()]


def fence_of(line: str) -> str:
    found = re.match(r"`{3,}", line.strip())
    return found.group(0) if found else ""


def split_fences(markdown: str):
    """Yield (line, is_code). A block closes only on a fence as long as the one that opened it."""
    open_fence = ""
    for line in markdown.split("\n"):
        fence = fence_of(line)
        was_open = open_fence
        if open_fence == "":
            open_fence = fence
        elif len(fence) >= len(open_fence):
            open_fence = ""
        yield line, bool(fence or was_open or open_fence)


def headings(markdown: str) -> list[str]:
    return [
        line.strip()
        for line, code in split_fences(markdown)
        if not code and re.match(r"#{1,3} ", line)
    ]


def section(markdown: str, heading: str) -> str:
    """The text under a heading, up to the next heading of the same or a higher level."""
    level = len(heading.split(" ")[0])
    kept, inside = [], False
    for line, code in split_fences(markdown):
        marker = None if code else re.match(r"(#+) ", line)
        if inside and marker and len(marker.group(1)) <= level:
            break
        if inside:
            kept.append(line)
        elif not code and line.strip() == heading:
            inside = True
    return "\n".join(kept)


def mermaid_blocks(markdown: str) -> list[str]:
    return re.findall(r"^```mermaid\n(.*?)^```$", markdown, re.M | re.S)


def without_comments(markdown: str) -> str:
    return re.sub(r" ?<!--.*?-->", "", markdown, flags=re.S)
