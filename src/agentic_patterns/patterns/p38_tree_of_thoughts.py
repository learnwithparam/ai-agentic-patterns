"""Try several choices at each step, keep the best few, and drop the rest."""

import random

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "broken seating rules"
BETTER = "lower"
GUARD = "score"
BROKEN = "return 0"
SIZE = 4
BRANCHES = 5
KEEP = 3
TRIES = 2


class Table(BaseModel):
    guests: list[str]


class Tables(BaseModel):
    tables: list[Table]


def naive(case: dict) -> list[list[str]]:
    """Ask for the whole seating plan at once."""
    seats = chat(
        f"{brief(case)}\n\nSeat all of them at {len(case['guests']) // SIZE} tables of {SIZE}.",
        schema=Tables,
    ).data
    return [table.guests for table in seats.tables]


def pattern(case: dict) -> list[list[str]]:
    """Fill one table at a time. Several partial plans stay alive."""
    plans: list[list[list[str]]] = [[]]
    for number in range(1, len(case["guests"]) // SIZE):
        grown = grow(case, plans)
        if not grown:
            show.step(f"table {number}", "no usable choice, so these guests stay unseated")
            return min(plans, key=lambda plan: score(case, plan))
        plans = sorted(grown, key=lambda plan: score(case, plan))[:KEEP]
        show.step(f"table {number}, broken rules in kept plans", [score(case, p) for p in plans])
    finished = [[*plan, left(case, plan)] for plan in plans]
    return min(finished, key=lambda plan: score(case, plan))


def grow(case: dict, plans: list) -> list:
    """Add one table to every kept plan. Ask again if no choice was usable."""
    for _ in range(TRIES):
        grown = [[*plan, table] for plan in plans for table in propose(case, plan)]
        if grown:
            return grown
    return []


def propose(case: dict, plan: list) -> list[list[str]]:
    """Branch: several different next tables from the guests who are left."""
    free = left(case, plan)
    choices = chat(
        f"{brief(case)}\n\nStill to seat: {', '.join(free)}.\nSuggest {BRANCHES} different "
        f"choices for the next table of {SIZE}, using only those names.",
        schema=Tables,
    ).data
    return [
        table.guests for table in choices.tables
        if len(set(table.guests)) == SIZE and set(table.guests) <= set(free)
    ]


def left(case: dict, plan: list) -> list[str]:
    seated = {guest for table in plan for guest in table}
    return [guest for guest in case["guests"] if guest not in seated]


def score(case: dict, plan: list) -> int:
    """The guard: code counts the rules a partial plan already breaks. Lower is better."""
    broken = 0
    for table in plan:
        here = set(table)
        broken += sum({a, b} <= here for a, b in case["apart"])
        broken += sum(len({a, b} & here) == 1 for a, b in case["together"])
    return broken


def brief(case: dict) -> str:
    apart = ", ".join(f"{a} and {b}" for a, b in case["apart"])
    together = ", ".join(f"{a} and {b}" for a, b in case["together"])
    return (
        f"Wedding guests: {', '.join(case['guests'])}.\n"
        f"These pairs must NOT share a table: {apart}.\n"
        f"These pairs MUST share a table: {together}."
    )


def measure(case: dict, plan: list) -> int:
    """Broken pairs, plus every guest who is missing or seated twice."""
    seated = [guest for table in plan for guest in table]
    wrong = sum(seated.count(guest) != 1 for guest in case["guests"])
    wrong += sum(max(len(table) - SIZE, 0) for table in plan)
    return wrong + score(case, plan)


# PART 2: the guest lists. Each has at least one plan that breaks nothing.


def wedding(names: str, hidden: list[str], seed: int, apart_count: int) -> dict:
    """Pick clashes only between people at different tables of one good plan."""
    rng = random.Random(seed)
    tables = [t.split() for t in hidden]
    home = {guest: n for n, table in enumerate(tables) for guest in table}
    guests = names.split()
    pairs = [(a, b) for i, a in enumerate(guests) for b in guests[i + 1:] if home[a] != home[b]]
    return {
        "guests": guests,
        "apart": rng.sample(pairs, apart_count),
        "together": [tuple(table[:2]) for table in tables],
    }


CASES = [
    wedding("Ada Ben Cal Dee Eli Fay Gus Hal Ivy Jon Kim Lou Mia Ned Oz Pia",
            ["Ada Eli Ivy Mia", "Ben Fay Jon Ned", "Cal Gus Kim Oz", "Dee Hal Lou Pia"],
            seed=5, apart_count=40),
    wedding("Amir Bea Cho Dina Ezra Finn Gita Hugo Ines Juno Kofi Lena Milo Nia Omar Pru",
            ["Amir Finn Kofi Pru", "Bea Gita Lena Milo", "Cho Hugo Nia Ezra",
             "Dina Ines Juno Omar"],
            seed=9, apart_count=40),
    wedding("Rae Sol Tom Uma Vic Wen Xan Yan Zoe Abe Bo Cy",
            ["Rae Vic Zoe Bo", "Sol Wen Abe Uma", "Tom Xan Yan Cy"],
            seed=2, apart_count=24),
]
