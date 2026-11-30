"""A measured number on a page comes from a saved run, not from memory.

Write the number and, right after it, a comment that says where it came from:
12<!-- from: docs/runs/routing.json#naive.value -->
"""

import json
import re

from common import ROOT, learner_pages, name

FROM = re.compile(r"(-?\d[\d,]*(?:\.\d+)?)(%?)\s*<!--\s*from:\s*(\S+?)#(\S+?)\s*-->")


def lookup(value, dotted: str):
    for key in dotted.split("."):
        if not isinstance(value, dict) or key not in value:
            return None
        value = value[key]
    return value


def number_problems(page: str) -> list[str]:
    found, matched = [], 0
    for shown, percent, run_file, dotted in FROM.findall(page):
        matched += 1
        path = ROOT / run_file
        if not path.exists():
            found.append(f"{run_file} does not exist: run `uv run verify`")
            continue
        value = lookup(json.loads(path.read_text()), dotted)
        if not isinstance(value, int | float):
            found.append(f"no number at {run_file}#{dotted}")
            continue
        places = len(shown.partition(".")[2])
        held = value * 100 if percent else value
        if round(held, places) != float(shown.replace(",", "")):
            found.append(f"the page says {shown}{percent}, {run_file}#{dotted} holds {value}")
    if len(re.findall(r"<!--\s*from:", page)) > matched:
        found.append("a from-comment has no number right before it")
    return found


def problems(entries) -> list[str]:
    return [
        f"{name(path)}: {problem}"
        for path in learner_pages(entries)
        for problem in number_problems(path.read_text())
    ]
