"""Open one assembly at a time, with the same agent calling itself for each part."""

import re

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "part totals that are right"
BETTER = "higher"
REPEATS = 3  # the gap is small, so every case runs three times
GUARD = "may_open"
BROKEN = "return True"
MAX_DEPTH = 6


class Part(BaseModel):
    name: str
    count: int


class Parts(BaseModel):
    parts: list[Part]


def naive(case: dict) -> dict[str, int]:
    """Give every drawing at once and ask for the shopping list."""
    drawings = "\n".join(case["drawings"].values())
    text = chat(
        f"{drawings}\n\nHow many of each basic part do we need to build one {case['root']}? "
        f"Basic parts: {', '.join(BASIC)}. Work it out, then end with one line per part:\n"
        "PART: <name> = <number>"
    ).text
    hits = re.findall(r"PART:\s*(.+?)\s*=\s*([\d,]+)", text)
    return {name.strip(" *").lower(): int(count.replace(",", "")) for name, count in hits}


def pattern(case: dict) -> dict[str, int]:
    return explode(case, case["root"], ())


def explode(case: dict, name: str, path: tuple) -> dict[str, int]:
    """Read one drawing, then call this function again for each part that has its own."""
    if not may_open(name, path):
        show.step("stopped", f"{name} is already open above, or too deep")
        return {}
    totals: dict[str, int] = {}
    for part in read_drawing(case, name):
        child = part.name.strip().lower()
        if child in case["drawings"]:
            inside = explode(case, child, (*path, name))
        else:
            inside = {child: 1}
        for item, count in inside.items():
            totals[item] = totals.get(item, 0) + count * part.count
    show.step(f"{'  ' * len(path)}{name}", totals)
    return totals


def may_open(name: str, path: tuple) -> bool:
    """The guard: never open a part inside itself, and never go too deep."""
    return name not in path and len(path) < MAX_DEPTH


def read_drawing(case: dict, name: str) -> list[Part]:
    """The only question the model gets: what is directly inside this one thing."""
    names = ", ".join([*case["drawings"], *BASIC])
    return chat(
        f"{case['drawings'][name]}\n\nList the direct parts of one {name} with their counts. "
        f"Use these names exactly: {names}.",
        schema=Parts,
    ).data.parts


def true_totals(case: dict, name: str, path: tuple = ()) -> dict[str, int]:
    """The same walk over the true tables."""
    totals: dict[str, int] = {}
    for child, count in case["truth"][name].items():
        if child in path:
            continue
        inside = (
            true_totals(case, child, (*path, name)) if child in case["truth"] else {child: 1}
        )
        for item, each in inside.items():
            totals[item] = totals.get(item, 0) + each * count
    return totals


def measure(case: dict, totals: dict) -> int:
    """One point for each basic part with the exact total."""
    truth = true_totals(case, case["root"])
    return sum(totals.get(item) == count for item, count in truth.items())


# PART 2: the shed drawings. Each has a sentence and the true table.

BASIC = ["stud", "rail", "board", "screw", "nail", "bracket", "hinge", "latch", "pane",
         "felt strip"]

DRAWINGS = {
    "shed": ("A shed has 3 solid walls, 1 front wall, 2 roof halves, 1 floor and 3 shelf units.",
             {"solid wall": 3, "front wall": 1, "roof half": 2, "floor": 1, "shelf unit": 3}),
    "solid wall": ("Each solid wall is 3 wall panels, joined by 7 brackets and 26 screws.",
                   {"wall panel": 3, "bracket": 7, "screw": 26}),
    "front wall": ("The front wall is 2 wall panels, 1 double door and 2 windows, with 9 "
                   "brackets.", {"wall panel": 2, "double door": 1, "window": 2, "bracket": 9}),
    "wall panel": ("A wall panel needs 1 frame, 14 boards and 56 nails.",
                   {"frame": 1, "board": 14, "nail": 56}),
    "frame": ("A frame is 5 studs and 3 rails, fixed with 17 nails and 4 brackets.",
              {"stud": 5, "rail": 3, "nail": 17, "bracket": 4}),
    "roof half": ("A roof half has 3 frames, 11 boards, 3 felt strips and 44 nails.",
                  {"frame": 3, "board": 11, "felt strip": 3, "nail": 44}),
    "floor": ("The floor uses 2 frames, 18 boards, 6 brackets and 72 screws.",
              {"frame": 2, "board": 18, "bracket": 6, "screw": 72}),
    "double door": ("A double door is 2 doors and 1 latch.", {"door": 2, "latch": 1}),
    "door": ("Each door takes 7 boards, 3 rails, 3 hinges and 38 screws.",
             {"board": 7, "rail": 3, "hinge": 3, "screw": 38}),
    "window": ("A window holds 2 shutters, 3 panes and 8 screws.",
               {"shutter": 2, "pane": 3, "screw": 8}),
    "shutter": ("A shutter is 4 boards, 2 rails, 2 hinges and 13 screws.",
                {"board": 4, "rail": 2, "hinge": 2, "screw": 13}),
    "shelf unit": ("A shelf unit is 1 frame, 3 shelves and 12 screws.",
                   {"frame": 1, "shelf": 3, "screw": 12}),
    "shelf": ("A shelf is 3 boards and 2 brackets, with 9 screws.",
              {"board": 3, "bracket": 2, "screw": 9}),
}


def shed(extra: dict) -> dict:
    table = {**DRAWINGS, **extra}
    return {
        "root": "shed",
        "drawings": {name: text for name, (text, _) in table.items()},
        "truth": {name: parts for name, (_, parts) in table.items()},
    }


CASES = [
    shed({}),
    shed({
        "shed": ("A long shed has 7 solid walls, 1 front wall, 4 roof halves, 2 floors and 9 "
                 "shelf units.", {"solid wall": 7, "front wall": 1, "roof half": 4, "floor": 2,
                                  "shelf unit": 9}),
    }),
    # The shutter note points back at its window. Without a guard this never ends.
    shed({
        "shutter": ("A shutter is 4 boards, 2 rails, 2 hinges and 13 screws. It also lists "
                    "1 window, the one it hangs on.",
                    {"board": 4, "rail": 2, "hinge": 2, "screw": 13, "window": 1}),
    }),
]
