"""Save each correction and show it to the model next time."""

from typing import Literal

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "expenses filed the house way"
BETTER = "higher"
GUARD = "remember"
BROKEN = "memory[expense] = category"
CATEGORIES = (
    "client care", "staff welfare", "office running", "marketing", "kit and tools", "travel"
)
Category = Literal[
    "client care", "staff welfare", "office running", "marketing", "kit and tools", "travel"
]


class Filing(BaseModel):
    category: Category


def naive(case: dict) -> list[str]:
    """Every expense is filed on its own. Corrections are fixed by hand and then lost."""
    return [file_one(expense, memory={}) for expense, _ in case["expenses"]]


def pattern(case: dict) -> list[str]:
    memory: dict[str, str] = {}
    filed = []
    for expense, house in case["expenses"]:
        category = file_one(expense, memory)
        filed.append(category)
        if category != house:
            # The bookkeeper puts it right, and we keep what they said.
            remember(memory, expense, house)
            show.step("corrected", f"{expense} -> {house}")
    return filed


def file_one(expense: str, memory: dict[str, str]) -> str:
    past = "".join(f"\n- {text}: {category}" for text, category in memory.items())
    lessons = f"\n\nThe bookkeeper corrected these before. Follow them:{past}" if past else ""
    return chat(
        f"File this studio expense under one of: {', '.join(CATEGORIES)}.{lessons}\n\n"
        f"Expense: {expense}",
        schema=Filing,
    ).data.category


def remember(memory: dict[str, str], expense: str, category: str) -> None:
    """The guard: a typo in a correction must not become a rule."""
    if category not in CATEGORIES:
        show.step("not saved, unknown category", category)
        return
    memory[expense] = category


def measure(case: dict, filed: list[str]) -> int:
    return sum(got == house for got, (_, house) in zip(filed, case["expenses"], strict=True))


# PART 2: two months of expenses, with the way this studio files each one
# The house habits: coffee for the studio is client care, since clients drink it.
# Software fees are office running. Flowers to clients are marketing.
# Train fares to a course are staff welfare. Prints for a pitch are client care.

CASES = [
    {
        "expenses": [
            ("Coffee beans for the studio, Bean Barrel", "client care"),
            ("Monthly design software fee, Pixelry", "office running"),
            ("Flowers sent to a client, Bloom Lane", "marketing"),
            ("Train fare to a type design course", "staff welfare"),
            ("Printed boards for a pitch meeting", "client care"),
            ("Oat milk and tea for the studio, Corner Shop", "client care"),
            ("Yearly font licence software fee, Typeset Co", "office running"),
            ("Bouquet for a client who moved office", "marketing"),
            ("Bus fare to a printing workshop course", "staff welfare"),
            ("Mounted prints for a client pitch", "client care"),
        ],
    },
    {
        "expenses": [
            ("Biscuits for the studio kitchen", "client care"),
            ("Cloud storage subscription fee", "office running"),
            ("Potted plant gifted to a client", "marketing"),
            ("Coach ticket to a branding course", "staff welfare"),
            ("Foam boards for the pitch on Tuesday", "client care"),
            ("Ground coffee, Bean Barrel", "client care"),
            ("Video call software, per month", "office running"),
            ("Orchid for a client's opening night", "marketing"),
            ("Tram fare to an animation course", "staff welfare"),
            ("Colour proofs for a pitch", "client care"),
        ],
    },
]
