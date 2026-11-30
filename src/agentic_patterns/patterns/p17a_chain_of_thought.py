"""Ask the model to work through the steps before it gives the final figure."""

import math
import re

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "group prices that are right"
BETTER = "higher"
GUARD = "read_total"
BROKEN = "return 0.0"
NO_WIN = "both versions priced every group, so the page says it did not win"


STEPS_FIRST = (
    "Work through it step by step. Count who pays for what, then apply the rules in order, "
    "showing each sum. "
)


def naive(case: dict) -> list[float | None]:
    """The fair first try: the same rules and answer line, with no word about steps."""
    return [quote(group, "Give the total price. ") for group, _ in case["groups"]]


def pattern(case: dict) -> list[float | None]:
    return [price_step_by_step(group) for group, _ in case["groups"]]


def price_step_by_step(group: str) -> float | None:
    """One change from the first try: ask for the working before the total."""
    return quote(group, STEPS_FIRST)


def quote(group: str, how: str) -> float | None:
    prompt = f"{RULES}\n\nGroup: {group}\n\n{how}End with one line: TOTAL: <number>"
    for _ in range(2):
        text = chat(prompt).text
        total = read_total(text)
        if total is not None:
            show.step("answer line", text.strip().splitlines()[-1])
            return total
        show.step("no total line, asking again")
    show.step("still no total line, so no price is quoted")
    return None


def read_total(text: str) -> float | None:
    """The guard: only a number on a TOTAL line counts, never one from the working."""
    found = re.findall(r"^\W*TOTAL:\W*\$?\s*([\d,]+(?:\.\d+)?)\W*$", text, re.M)
    return float(found[-1].replace(",", "")) if found else None


def price(group: dict) -> float:
    """The true price, worked out by code from the same rules."""
    adults, children = group["adults"], group["children"]
    seniors, infants = group["seniors"], group["infants"]
    paying = adults + children + seniors
    tickets = adults * 48 + children * 31 + seniors * 36
    if paying >= 25:
        tickets *= 0.85
    elif paying >= 12:
        tickets *= 0.90
    if group["weekend"]:
        tickets += paying * 4
    fast = group["fast_passes"] * 17
    cars = math.ceil((paying + infants) / 5) if group["drive"] else 0
    free_lunches = paying // 10
    lunches = max(group["lunches"] - free_lunches, 0) * 13.5
    return round(tickets + fast + cars * 9 + lunches, 2)


def measure(case: dict, totals: list) -> int:
    """Each group counts when the price is right to the cent."""
    return sum(
        got is not None and abs(got - price(group)) < 0.01
        for (_, group), got in zip(case["groups"], totals, strict=True)
    )


# PART 2: the price rules and the groups

RULES = (
    "Theme park group prices, applied in this order.\n"
    "1. Ticket: adult $48, child (3 to 15) $31, senior (65 and over) $36. Under 3 is free.\n"
    "2. Count how many people pay. If 12 to 24 people pay, take 10% off tickets. If 25 or "
    "more people pay, take 15% off.\n"
    "3. On a weekend add $4 per paying visitor, after the discount.\n"
    "4. A fast pass is $17 each, never discounted.\n"
    "5. If the group drives, parking is $9 per car and a car holds 5 people, infants too.\n"
    "6. Lunch is $13.50 each. One lunch is free for every full 10 paying visitors."
)


def booking(ages, weekend, fast_passes, drive, lunches, note) -> tuple[str, dict]:
    """The words the model reads, and the facts code needs, made from the same list."""
    words = (
        f"{note} Ages on the booking form: {', '.join(map(str, ages))}. "
        f"{'They drive.' if drive else 'They come by train.'} "
        f"{fast_passes} fast passes and {lunches} lunches."
    )
    facts = dict(
        adults=sum(16 <= a < 65 for a in ages), children=sum(3 <= a <= 15 for a in ages),
        seniors=sum(a >= 65 for a in ages), infants=sum(a < 3 for a in ages),
        weekend=weekend, fast_passes=fast_passes, drive=drive, lunches=lunches,
    )
    return words, facts


CASES = [
    {"groups": [
        booking([34, 41, 11, 12, 10, 68, 11, 10, 12, 12, 2, 10, 11, 65, 16, 15, 9, 38, 10, 11],
                True, 9, True, 17, "A scout trip on a Saturday."),
        booking([72, 70, 44, 42, 15, 13, 8, 2, 1, 39, 16, 6, 67, 64, 11, 3, 29],
                False, 6, True, 12, "A family reunion on a Tuesday."),
    ]},
    {"groups": [
        booking([23, 31, 45, 52, 66, 28, 33, 39, 47, 58, 61, 64, 65, 22, 27, 36, 44, 51, 63, 69,
                 24, 35, 48, 57, 30, 41, 55], False, 14, False, 26, "An office outing, Friday."),
        booking([9, 9, 8, 9, 10, 9, 9, 2, 37, 35, 9, 8, 41, 9, 10, 9, 65, 3, 9],
                True, 11, True, 13, "A birthday party on a Sunday."),
    ]},
    {"groups": [
        booking([13, 14, 13, 14, 14, 13, 16, 13, 14, 13, 15, 14, 13, 16, 14, 13, 14, 15, 13, 14,
                 44, 29, 66, 13, 14, 16, 13], False, 20, False, 19, "A school visit on a Monday."),
        booking([68, 71, 66, 80, 65, 77, 69, 73, 52, 48, 33, 29, 61, 64, 14, 12, 7, 5, 2, 2, 1],
                True, 3, True, 15, "A club day out on a Saturday."),
    ]},
]
