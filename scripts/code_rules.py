"""Rules for code and commands: readable files, one home for model names, real commands."""

import ast
import io
import re
import tokenize

from common import CODE, ROOT, code_path, learner_pages, name
from plain_english import hard_words, reading_grade, sentences_of

PART_ONE_LINES = 150
FILE_LINES = 260
SHORT_NAMES = {"ctx", "cfg", "res", "resp", "tmp", "msg", "msgs"}
MODEL_ID = re.compile(r"\b(claude-(?:opus|sonnet|haiku|fable|3)[a-z0-9.-]*|gpt-\d|gemini-\d)", re.I)


def readable_problems(path) -> list[str]:
    source = path.read_text()
    lines = source.split("\n")
    marker = next((i for i, line in enumerate(lines) if line.startswith("# PART 2")), len(lines))
    found = []
    if marker > PART_ONE_LINES:
        found.append(f"the idea is {marker} lines, keep it to {PART_ONE_LINES} before '# PART 2'")
    if len(lines) > FILE_LINES:
        found.append(f"{len(lines)} lines, keep the file to {FILE_LINES}")
    tree = ast.parse(source)
    doc = ast.get_docstring(tree)
    if not doc or "\n" in doc.strip():
        found.append("start with a one-line docstring; the story belongs on the page")
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    used |= {n.arg for n in ast.walk(tree) if isinstance(n, ast.arg)}
    found += [f'spell out the name "{short}"' for short in sorted(used & SHORT_NAMES)]
    tokens = tokenize.generate_tokens(io.StringIO(source).readline)
    comments = [t.string.lstrip("# ") for t in tokens if t.type == tokenize.COMMENT]
    sentences = [s for c in comments for s in sentences_of(c)]
    found += [f"comment word {p}" for p in hard_words(" ".join(comments))]
    if len(sentences) >= 5 and reading_grade(sentences) > 6:
        found.append(f"comments read at grade {reading_grade(sentences):.1f}, above 6")
    if "—" in source:
        found.append("em dash")
    return found


def model_problems() -> list[str]:
    """Model names live in llm.py only, so a model change is one edit."""
    skip = {CODE / "llm.py"}
    files = [*ROOT.glob("src/**/*.py"), *ROOT.glob("tests/**/*.py"), *ROOT.glob("docs/**/*.md")]
    files += [ROOT / "README.md", ROOT / "env.example"]
    return [
        f"{name(path)}: model id {found[0]!r}; only llm.py may name a model"
        for path in files
        if path.exists() and path not in skip and (found := MODEL_ID.findall(path.read_text()))
    ]


def link_problems(entries) -> list[str]:
    """The canvas site asks for a sign-in, so a public page must not send a reader there."""
    return [
        f"{name(path)}: links to the canvas site, which needs a sign-in"
        for path in [*learner_pages(entries), ROOT / "docs" / "glossary.md"]
        if "canvas.learnwithparam.com" in path.read_text()
    ]


def command_problems(entries, slugs: set[str]) -> list[str]:
    found = []
    for path in [*learner_pages(entries), ROOT / "AGENTS.md"]:
        text = path.read_text()
        for used in re.findall(r"uv run (?:lab|verify) +([^\s`|#]+)", text):
            if used != "<slug>" and used not in slugs:
                found.append(f"{name(path)}: `uv run ... {used}` is not a pattern slug")
        if re.search(r"^\s*make \w|`make \w", text, re.M):
            found.append(f"{name(path)}: there is no Makefile; use uv run")
    return found


def problems(entries, slugs: set[str]) -> list[str]:
    found = [
        f"{name(code_path(e))}: {problem}"
        for e in entries if code_path(e).exists()
        for problem in readable_problems(code_path(e))
    ]
    found += model_problems() + link_problems(entries)
    return found + command_problems(entries, slugs)
