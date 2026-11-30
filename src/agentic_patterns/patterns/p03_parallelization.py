"""Run calls that do not depend on each other at the same time."""

import time
from concurrent.futures import ThreadPoolExecutor

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "seconds spent waiting"
BETTER = "lower"
GUARD = "empty_parts"
BROKEN = "return []"


def naive(case: dict) -> dict:
    """Write the parts one after another."""
    start = time.perf_counter()
    copy = {name: write_part(case, name) for name in PARTS}
    return {"copy": copy, "seconds": time.perf_counter() - start}


def pattern(case: dict) -> dict:
    start = time.perf_counter()
    copy = write_all(case, list(PARTS))
    for name in empty_parts(copy):
        show.step("part came back empty, writing again", name)
        copy[name] = write_part(case, name)
    still = empty_parts(copy)
    if still:
        raise RuntimeError(f"no copy for {still}, so nothing is published")
    return {"copy": copy, "seconds": time.perf_counter() - start}


def write_all(case: dict, names: list[str]) -> dict[str, str]:
    """Fan out: one thread for each part. Then gather them under their names."""
    with ThreadPoolExecutor(max_workers=len(names)) as pool:
        texts = pool.map(lambda name: write_part(case, name), names)
        return dict(zip(names, texts, strict=True))


def write_part(case: dict, name: str) -> str:
    return chat(f"New menu item: {case['dish']}\n\nWrite {PARTS[name]}").text.strip()


def empty_parts(copy: dict[str, str]) -> list[str]:
    """The guard: every part must have words before anything is published."""
    return [name for name in PARTS if not copy.get(name, "").strip()]


def measure(case: dict, made: dict) -> float:
    """Wall clock seconds, with a large charge for any part that is missing."""
    return round(made["seconds"] + 100 * len(empty_parts(made["copy"])), 1)


# PART 2: the parts of the copy and the new dishes

PARTS = {
    "menu line": "the line for the printed menu, under 25 words.",
    "social post": "a social media post of about 60 words.",
    "window sign": "a window sign of under 12 words.",
    "staff note": "a note of about 80 words so the servers can describe it.",
    "allergen card": "a short allergen card listing what a guest should be told.",
    "email": "a short email of about 100 words to regular customers.",
}

CASES = [
    {"dish": "Roast squash and sage flatbread with whipped feta and chilli honey."},
    {"dish": "Cold brew tiramisu with a hazelnut crumb, served in a glass."},
    {"dish": "Smoked trout kedgeree with a soft egg and lime pickle."},
]
