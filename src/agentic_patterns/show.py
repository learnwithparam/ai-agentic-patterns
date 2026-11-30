"""All screen output, so a pattern file holds only the idea."""

import json
from typing import Any


def heading(text: str) -> None:
    print(f"\n== {text}")


def step(label: str, value: Any = "") -> None:
    """One line of progress inside a pattern."""
    text = value if isinstance(value, str) else json.dumps(value, default=str)
    text = " ".join(text.split())
    print(f"  {label}: {text[:300]}" if text else f"  {label}")


def outcome(value: Any) -> None:
    print(value if isinstance(value, str) else json.dumps(value, indent=2, default=str))


def table(rows: list[tuple], headers: tuple) -> None:
    cells = [tuple(str(c) for c in row) for row in [headers, *rows]]
    widths = [max(len(row[i]) for row in cells) for i in range(len(headers))]
    for row in cells:
        print("  ".join(c.ljust(w) for c, w in zip(row, widths, strict=True)).rstrip())
