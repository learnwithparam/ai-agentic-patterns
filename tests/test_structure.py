"""Walk the roadmap: every pattern is complete, and no file is left over."""

import json
import os
import re
import sys
from pathlib import Path

from agentic_patterns import runner
from agentic_patterns.roadmap import PATTERNS, TRACKS

ROOT = Path(__file__).resolve().parents[1]
ONLY = [s for s in os.getenv("ONLY", "").split(",") if s]
CHOSEN = [p for p in PATTERNS if not ONLY or p.slug in ONLY]


def test_runs_from_the_repo_environment():
    assert Path(sys.prefix).resolve() == (ROOT / ".venv").resolve(), "run this with `uv run`"


def test_roadmap_has_no_duplicates():
    for field in ("number", "slug", "title", "job"):
        values = [getattr(p, field) for p in PATTERNS]
        assert len(values) == len(set(values)), f"two patterns share a {field}"
    assert {p.track for p in PATTERNS} == set(TRACKS)


def test_every_pattern_is_complete():
    missing = [
        str(path.relative_to(ROOT))
        for p in CHOSEN
        for path in (
            runner.code_path(p),
            ROOT / "docs" / "patterns" / f"{p.slug}.md",
            ROOT / "tests" / "promises" / f"test_{p.slug.replace('-', '_')}.py",
            runner.run_path(p),
        )
        if not path.exists()
    ]
    assert not missing, "\n".join(missing)


def test_every_pattern_has_the_same_surface():
    for entry in (p for p in CHOSEN if runner.code_path(p).exists()):
        module = runner.load(entry)
        for name in ("CASES", "MEASURE", "BETTER", "GUARD", "BROKEN", *runner.MODES, "measure"):
            assert hasattr(module, name), f"{entry.slug} has no {name}"
        assert module.BETTER in ("higher", "lower"), entry.slug
        assert len(module.CASES) >= 2, f"{entry.slug} needs at least two cases"


def test_saved_runs_show_the_pattern_winning():
    for entry in (p for p in CHOSEN if runner.run_path(p).exists()):
        saved = json.loads(runner.run_path(entry).read_text())
        if runner.beats(saved):
            continue
        # A lesson may lose, but only when its code says so and its page says so.
        assert getattr(runner.load(entry), "NO_WIN", ""), f"{entry.slug}: does not beat naive"
        page = (ROOT / "docs" / "patterns" / f"{entry.slug}.md").read_text()
        assert "did not win" in page, f"{entry.slug}: the page must say it did not win"


def test_a_no_win_note_does_not_stale_a_run():
    code = b'BETTER = "higher"\nCASES = []\n'
    noted = b'BETTER = "higher"\nNO_WIN = "a tie"\nCASES = []\n'
    assert runner.model_input(noted) == code
    assert runner.model_input(code) == code


def test_no_file_is_left_over():
    modules = {f"{p.module}.py" for p in PATTERNS} | {"__init__.py"}
    pages = {f"{p.slug}.md" for p in PATTERNS}
    extra = [f.name for f in (runner.PACKAGE / "patterns").glob("*.py") if f.name not in modules]
    extra += [f.name for f in (ROOT / "docs" / "patterns").glob("*.md") if f.name not in pages]
    assert not extra, f"not in the roadmap: {extra}"


def test_every_link_between_pages_resolves():
    if ONLY:  # a page may link to a pattern someone else is still writing
        return
    broken = [
        f"{page.relative_to(ROOT)}: {target}"
        for page in [ROOT / "README.md", *(ROOT / "docs").rglob("*.md")]
        for target in re.findall(r"\]\((?!https?:|#)([^)#\s]+)", page.read_text())
        if "images/canvas" not in target and not (page.parent / target).exists()
    ]
    assert not broken, "\n".join(broken)
