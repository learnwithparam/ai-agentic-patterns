"""Every pattern page tells one story in the same order."""

import ast
import re

from common import code_path, headings, name, page_path, section, test_path

SHAPE = [
    "## The problem",
    "## How it works",
    "### The flow",
    "### Concepts",
    "## Run it",
    "## Prove it",
    "## Stuck points",
    "## What to watch for",
    "## Where to go next",
]
PRODUCTS = ["Claude", "Anthropic", "OpenAI", "litellm", "Haiku", "Sonnet", "SQLite", "Pydantic"]
# The title of this one pattern names the library it teaches.
PRODUCT_TITLES = {"pydantic-validation"}


def constant(entry, wanted: str) -> str | None:
    for node in ast.parse(code_path(entry).read_text()).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) == wanted:
            return ast.literal_eval(node.value)
    return None


def page_problems(entry, page: str) -> list[str]:
    found = []
    top = headings(page)
    if not top or top[0] != f"# {entry.title}":
        found.append(f'the first heading must be "# {entry.title}"')
    for wanted in SHAPE:
        if top.count(wanted) != 1:
            found.append(f'needs "{wanted}" exactly once')
    present = [h for h in top if h in SHAPE]
    if present != [h for h in SHAPE if h in present]:
        found.append("headings are out of order")
    named = "\n".join(top) + section(page, "## The problem")
    if entry.slug not in PRODUCT_TITLES:
        found += [
            f'names the product "{p}" in a heading or the problem'
            for p in PRODUCTS if re.search(rf"\b{p}\b", named)
        ]
    run = section(page, "## Run it")
    for command in (f"uv run lab {entry.slug} naive", f"uv run lab {entry.slug}\n"):
        if command not in run:
            found.append(f'"Run it" needs the line: {command.strip()}')
    prove = section(page, "## Prove it")
    for mode in ("naive", "pattern"):
        if f"from: docs/runs/{entry.slug}.json#{mode}.value" not in prove:
            found.append(f'"Prove it" needs the {mode} number with its from-comment')
    if code_path(entry).exists():
        guard = constant(entry, "GUARD")
        if not guard or f"`{guard}`" not in prove:
            found.append(f'"Prove it" must name the guard `{guard}`')
    if f"uv run pytest tests/promises/{test_path(entry).name}" not in prove:
        found.append('"Prove it" must give the test command for the break-it step')
    if "<!-- canvas -->" not in section(page, "## How it works"):
        found.append('"How it works" needs the drawing block')
    return found


def problems(entries) -> list[str]:
    found = []
    for entry in entries:
        path = page_path(entry)
        if path.exists():
            found += [f"{name(path)}: {p}" for p in page_problems(entry, path.read_text())]
    return found
