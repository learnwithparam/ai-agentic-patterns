"""Load a pattern, run it, and let code measure what it did."""

import hashlib
import importlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from types import ModuleType
from typing import Any

from agentic_patterns import llm
from agentic_patterns.roadmap import Pattern

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = Path(__file__).resolve().parent
MODES = ("naive", "pattern")


@dataclass
class Result:
    measure: float
    outcome: Any
    usage: llm.Usage


def code_path(entry: Pattern) -> Path:
    return PACKAGE / "patterns" / f"{entry.module}.py"


def load(entry: Pattern) -> ModuleType:
    return importlib.import_module(f"agentic_patterns.patterns.{entry.module}")


def run(module: ModuleType, mode: str, case: Any) -> Result:
    before = llm.METER.copy()
    made = getattr(module, mode)(case)
    return Result(module.measure(case, made), made, llm.METER.minus(before))


def model_input(source: bytes) -> bytes:
    """The code without its no-win note, which reports a result and changes no run."""
    lines = source.splitlines(keepends=True)
    return b"".join(line for line in lines if not line.startswith(b"NO_WIN = "))


def input_hash(entry: Pattern) -> str:
    """Changes when the pattern, the model wrapper or the model changes."""
    digest = hashlib.sha256()
    digest.update(model_input(code_path(entry).read_bytes()))
    digest.update((PACKAGE / "llm.py").read_bytes())
    digest.update(llm.FAST.encode())
    return digest.hexdigest()[:16]


def run_path(entry: Pattern) -> Path:
    return ROOT / "docs" / "runs" / f"{entry.slug}.json"


def record(entry: Pattern) -> dict:
    """Run both versions on every case and save the totals."""
    module = load(entry)
    saved: dict[str, Any] = {
        "slug": entry.slug,
        "measure": module.MEASURE,
        "better": module.BETTER,
        "model": llm.FAST,
        "cases": len(module.CASES),
        "repeats": repeats(module),
        "input_hash": input_hash(entry),
    }
    for mode in MODES:
        turns = range(repeats(module))
        results = [run(module, mode, case) for _ in turns for case in module.CASES]
        usage = [asdict(r.usage) for r in results]
        saved[mode] = {
            "value": round(sum(r.measure for r in results), 2),
            "per_case": [r.measure for r in results],
            "calls": sum(u["calls"] for u in usage),
            "tokens": sum(u["input_tokens"] + u["output_tokens"] for u in usage),
            "cost_usd": round(sum(u["cost_usd"] for u in usage), 5),
        }
    run_path(entry).write_text(json.dumps(saved, indent=2) + "\n")
    return saved


def repeats(module: ModuleType) -> int:
    """A pattern with a small gap runs every case more than once and adds the results."""
    return getattr(module, "REPEATS", 1)


def beats(saved: dict) -> bool:
    naive, pattern = saved["naive"]["value"], saved["pattern"]["value"]
    return pattern > naive if saved["better"] == "higher" else pattern < naive
