"""The three commands: lab, verify, check."""

import argparse
import os
import subprocess
import sys

from agentic_patterns import llm, runner, show
from agentic_patterns.roadmap import PATTERNS, TRACKS, Pattern, find


def lab() -> None:
    parser = argparse.ArgumentParser(prog="uv run lab", description="Run one pattern.")
    parser.add_argument("slug", nargs="?")
    parser.add_argument("mode", nargs="?", choices=["naive"])
    parser.add_argument("--case", type=int, default=1)
    args = parser.parse_args()
    if not args.slug:
        return _list()
    entry = _entry(args.slug)
    module = runner.load(entry)
    if not 1 <= args.case <= len(module.CASES):
        parser.error(f"--case takes 1 to {len(module.CASES)}")
    mode = args.mode or "pattern"
    show.heading(f"{entry.title} ({mode})")
    print(entry.job)
    result = _guarded(lambda: runner.run(module, mode, module.CASES[args.case - 1]))
    show.heading("Outcome")
    show.outcome(result.outcome)
    show.heading("Measure")
    print(f"{module.MEASURE}: {result.measure} ({module.BETTER} is better)")
    used = result.usage
    print(
        f"{_calls(used.calls)}, {used.input_tokens + used.output_tokens} tokens, "
        f"about ${used.cost_usd:.5f}"
    )


def _calls(count: int) -> str:
    return f"{count} model call{'' if count == 1 else 's'}"


def verify() -> None:
    parser = argparse.ArgumentParser(prog="uv run verify", description="Paid: run for real.")
    parser.add_argument("slugs", nargs="*")
    args = parser.parse_args()
    os.environ["AUTO"] = "1"
    entries = [_entry(s) for s in args.slugs] or list(PATTERNS)
    rows, failed = [], []
    for entry in entries:
        show.heading(entry.slug)
        try:
            saved = runner.record(entry)
        except (llm.SetupError, llm.SpendCapReached) as error:
            sys.exit(str(error))
        except Exception as error:  # one broken pattern must not hide the rest
            failed.append(f"{entry.slug}: {type(error).__name__}: {error}")
            continue
        naive, pattern = saved["naive"], saved["pattern"]
        verdict = "better" if runner.beats(saved) else "NOT BETTER"
        if verdict != "better" and not getattr(runner.load(entry), "NO_WIN", ""):
            failed.append(f"{entry.slug}: the pattern did not beat the naive version")
        rows.append((entry.slug, saved["measure"], naive["value"], pattern["value"], verdict))
    show.heading("Summary")
    show.table(rows, ("pattern", "measure", "naive", "with pattern", "verdict"))
    print(f"\n{_calls(llm.METER.calls)}, about ${llm.METER.cost_usd:.4f}")
    for line in failed:
        print(f"FAIL {line}")
    sys.exit(1 if failed else 0)


def check() -> None:
    script = runner.ROOT / "scripts" / "check.py"
    sys.exit(subprocess.call([sys.executable, str(script), *sys.argv[1:]], cwd=runner.ROOT))


def _list() -> None:
    for track in TRACKS:
        show.heading(track)
        show.table([(p.slug, p.job) for p in PATTERNS if p.track == track], ("slug", "job"))
    print("\nRun one:  uv run lab <slug> naive   then   uv run lab <slug>")


def _entry(slug: str) -> Pattern:
    entry = find(slug)
    if entry is None:
        sys.exit(f"No pattern is called '{slug}'. Run `uv run lab` to see them all.")
    return entry


def _guarded(call):
    try:
        return call()
    except (llm.SetupError, llm.SpendCapReached) as error:
        sys.exit(str(error))
