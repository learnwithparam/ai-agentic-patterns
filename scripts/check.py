"""The one gate, offline. `uv run check`, or `uv run check <slug>...` while you write."""

import json
import os
import subprocess
import sys

import code_rules
import glossary
import mermaid
import mutate
import page_numbers
import page_shape
import plain_english
import readme
from common import ROOT

from agentic_patterns import runner
from agentic_patterns.roadmap import PATTERNS, find


def command(*args: str):
    def run() -> list[str]:
        done = subprocess.run(args, capture_output=True, text=True, cwd=ROOT)
        output = (done.stdout + done.stderr).strip()
        return [] if done.returncode == 0 else [output[-4000:]]

    return run


def stale_runs(entries) -> list[str]:
    """Warn only: re-running costs money, so it is never forced here."""
    return [
        f"docs/runs/{e.slug}.json is out of date: uv run verify {e.slug}"
        for e in entries
        if runner.code_path(e).exists() and runner.run_path(e).exists()
        and json.loads(runner.run_path(e).read_text())["input_hash"] != runner.input_hash(e)
    ]


def plain_rules() -> list[str]:
    files = ["README.md", *sorted(str(p.relative_to(ROOT)) for p in (ROOT / "docs").rglob("*.md"))]
    return command("node", "scripts/plain-rules.mjs", *files)()


def main(slugs: list[str]) -> int:
    unknown = [s for s in slugs if not find(s)]
    if unknown:
        print(f"unknown slug: {', '.join(unknown)}")
        return 2
    entries = [find(s) for s in slugs] or list(PATTERNS)
    known = {p.slug for p in PATTERNS}
    os.environ["ONLY"] = ",".join(slugs)
    gates = {
        "lock": command("uv", "lock", "--check"),
        "ruff": command("uv", "run", "--no-sync", "ruff", "check", "src", "scripts", "tests"),
        "tests": command("uv", "run", "--no-sync", "pytest"),
        "plain English": lambda: plain_english.problems(entries),
        "plain rules": plain_rules,
        "page shape": lambda: page_shape.problems(entries),
        "glossary": lambda: glossary.problems(entries, whole=not slugs),
        "diagrams": lambda: mermaid.problems(entries),
        "page numbers": lambda: page_numbers.problems(entries),
        "code rules": lambda: code_rules.problems(entries, known),
        "README": readme.problems,
        "guards bite": lambda: mutate.problems(entries),
    }
    failed = 0
    for label, gate in gates.items():
        found = gate()
        failed += bool(found)
        print(f"{'FAIL' if found else 'ok  '} {label}")
        for problem in found:
            print(f"       {problem}")
    for warning in stale_runs(entries):
        print(f"warn {warning}")
    print(f"\n{failed} of {len(gates)} gates failed." if failed else "\nAll gates passed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
