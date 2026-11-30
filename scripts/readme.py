"""The README is built from the roadmap. Write it with: uv run python scripts/readme.py"""

from common import ROOT, page_path

from agentic_patterns.roadmap import PATTERNS, TRACKS

INTRO = """# Agentic Patterns

Each pattern starts with a job that goes wrong. Then one idea fixes it, and code counts the change.
For example, one big prompt can lose a detail that short steps keep.

## Start here

You need [uv](https://docs.astral.sh/uv/) and a model key.

```bash
uv sync
cp env.example .env
uv run lab
uv run lab prompt-chaining naive
uv run lab prompt-chaining
```

Paste your key into the new file before the last two lines. `uv sync` builds a private
environment in this folder, so it cannot clash with your other projects.

Add `--case 2` to try another input. To check your own edits, run `uv run check`. It needs no key.
To measure every pattern again with a real model, run `uv run verify`. That one costs money.

## The patterns
"""

OUTRO = """
## What is left out

Computer use needs a virtual machine. Screens that the model draws need a web app.
Neither fits a pattern you run in one file.
"""


def render() -> str:
    parts = [INTRO]
    for track in TRACKS:
        parts.append(f"### {track}\n\n| Pattern | Job | Run |\n| --- | --- | --- |")
        for entry in (p for p in PATTERNS if p.track == track):
            link = f"[{entry.title}]({page_path(entry).relative_to(ROOT)})"
            parts.append(f"| {link} | {entry.job} | `uv run lab {entry.slug}` |")
        parts.append("")
    return "\n".join(parts) + OUTRO


def problems() -> list[str]:
    path = ROOT / "README.md"
    if path.read_text() != render():
        return ["README.md does not match the roadmap: uv run python scripts/readme.py"]
    return []


if __name__ == "__main__":
    (ROOT / "README.md").write_text(render())
    print("README.md written.")
