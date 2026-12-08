"""Every pattern page tells one story in the same order."""

import ast
import re

from common import code_path, headings, mermaid_blocks, name, page_path, section, test_path

SHAPE = [
    "## 1. Hook & Goal",
    "## 2. Picture & Mental Model",
    "## 3. Hands-On Steps",
    "## 4. Code Pointer",
    "## 5. Self-Check",
]
HOOK, PICTURE, STEPS, CODE_POINTER, SELF_CHECK = SHAPE
PRODUCTS = ["Claude", "Anthropic", "OpenAI", "litellm", "Haiku", "Sonnet", "SQLite", "Pydantic"]
# The title of this one pattern names the library it teaches.
PRODUCT_TITLES = {"pydantic-validation"}


def constant(entry, wanted: str) -> str | None:
    for node in ast.parse(code_path(entry).read_text()).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) == wanted:
            return ast.literal_eval(node.value)
    return None


def part_problems(page: str) -> list[str]:
    """What the five parts of a lesson page each need."""
    found = []
    hook = section(page, HOOK)
    for label in ("**The problem:**", "**Your goal:**"):
        if label not in hook:
            found.append(f'part 1 needs a line that starts "{label}"')
    picture = section(page, PICTURE)
    if not re.search(r"^!\[[^\]]*\]\([^)]+\)", picture, re.M) and not mermaid_blocks(picture):
        found.append("part 2 needs a picture or a diagram")
    if not re.search(r"^\|[\s:|-]+\|\s*$", picture, re.M):
        found.append("part 2 needs a table")
    steps = re.split(r"^### ", section(page, STEPS), flags=re.M)[1:]
    if not steps:
        found.append('part 3 needs "### Step N:" headings')
    for step in steps:
        title = step.split("\n")[0].strip()
        if not re.match(r"Step \d+: \S", title):
            found.append(f'step heading "### {title[:40]}" must read "### Step N: what you do"')
        if not re.search(r"^(Expect:|\*\*Expect:\*\*)", step, re.M):
            found.append(f'step "{title[:40]}" has no Expect line')
        if "**Fix if stuck:**" not in step:
            found.append(f'step "{title[:40]}" has no "**Fix if stuck:**" line')
    if not re.search(r"`[^`]+`", section(page, CODE_POINTER)):
        found.append("part 4 names the files in backticks")
    check = section(page, SELF_CHECK)
    for label in ("**Question:**", "**Answer:**", "**Next:**"):
        if label not in check:
            found.append(f'part 5 needs a line that starts "{label}"')
    return found


def page_problems(entry, page: str) -> list[str]:
    found = []
    top = [h for h in headings(page) if not h.startswith("### ")]
    if not top or top[0] != f"# {entry.title}":
        found.append(f'the first heading must be "# {entry.title}"')
    if top[1:] != SHAPE:
        found.append(f'the ## headings must be exactly "{SHAPE[0]}" to "{SHAPE[-1]}", in order')
        return found
    found += part_problems(page)
    named = "\n".join(top) + section(page, HOOK)
    if entry.slug not in PRODUCT_TITLES:
        found += [
            f'names the product "{p}" in a heading or the problem'
            for p in PRODUCTS if re.search(rf"\b{p}\b", named)
        ]
    steps = section(page, STEPS)
    for command in (f"uv run lab {entry.slug} naive", f"uv run lab {entry.slug}\n"):
        if command not in steps:
            found.append(f'"Hands-On Steps" needs the line: {command.strip()}')
    for mode in ("naive", "pattern"):
        if f"from: docs/runs/{entry.slug}.json#{mode}.value" not in steps:
            found.append(f'"Hands-On Steps" needs the {mode} number with its from-comment')
    if code_path(entry).exists():
        guard = constant(entry, "GUARD")
        if not guard or f"`{guard}`" not in steps:
            found.append(f'"Hands-On Steps" must name the guard `{guard}`')
    if f"uv run pytest tests/promises/{test_path(entry).name}" not in steps:
        found.append('"Hands-On Steps" must give the test command for the break-it step')
    if "<!-- canvas -->" not in section(page, PICTURE):
        found.append('"Picture & Mental Model" needs the drawing block')
    return found


def problems(entries) -> list[str]:
    found = []
    for entry in entries:
        path = page_path(entry)
        if path.exists():
            found += [f"{name(path)}: {p}" for p in page_problems(entry, path.read_text())]
    return found
