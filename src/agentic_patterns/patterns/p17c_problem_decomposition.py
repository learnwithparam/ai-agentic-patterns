"""Split a big sum into small questions, and let code put the answers together."""

import math
import re

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "cost lines that are right"
BETTER = "higher"
NO_WIN = "the gap changes sides between runs, so the page says the pattern did not win"
GUARD = "read_answer"
BROKEN = "return 0.0"


def naive(case: dict) -> dict[str, float]:
    """One question: cost the whole weekend."""
    labels = [f"{event} {part}".upper() for event in case["events"] for part in LINES]
    endings = "\n".join(f"{label}: <number>" for label in labels)
    text = chat(
        f"{all_rules()}\n\n{order_text(case)}\n\nWork out each part of each event. "
        f"End with these lines:\n{endings}",
        max_tokens=8000,
    ).text
    found = {}
    for label in labels:
        hits = re.findall(rf"{label}:\W*\$?\s*([\d,]+(?:\.\d+)?)", text)
        if hits:
            found[label.lower()] = float(hits[-1].replace(",", ""))
    return found


def pattern(case: dict) -> dict[str, float]:
    costs = {
        f"{event} {part}": solve(order_text(case), part, event)
        for event in case["events"]
        for part in LINES
    }
    show.step("total, added by code", f"${sum(costs.values()):,.2f}")
    return costs


def solve(order: str, name: str, event: str = "event") -> float:
    """One small question with only the rule it needs."""
    prompt = (
        f"{LINES[name]}\n\nOrder:\n{order}\n\nCost only the {name} of the {event}. "
        "Show your sums. End with one line: ANSWER: <number>"
    )
    for _ in range(2):
        value = read_answer(chat(prompt).text)
        if value is not None:
            show.step(f"{event} {name}", f"${value:,.2f}")
            return value
    raise RuntimeError(f"no answer for {event} {name}, so no quote is sent")


def read_answer(text: str) -> float | None:
    """The guard: a part with no answer line is not counted as zero."""
    hits = re.findall(r"ANSWER:\W*\$?\s*([\d,]+(?:\.\d+)?)", text)
    return float(hits[-1].replace(",", "")) if hits else None


def true_costs(facts: dict) -> dict[str, float]:
    """The same rules, worked by code."""
    adults, children, hours = facts["adults"], facts["children"], facts["hours"]
    guests = adults + children
    food = adults * 42 + children * 21 + facts["vegan"] * 3.5
    drinks = math.ceil(adults * 3 / 5) * 14 + math.ceil(guests * 2 / 8) * 6
    waiters = math.ceil(guests / 18)
    normal, extra = min(hours, 6), max(hours - 6, 0)
    staff = waiters * (normal * 22 + extra * 33)
    plates = math.ceil(guests * 3 * 1.1) * 0.45
    glasses = math.ceil(guests * 4 * 1.1) * 0.30
    km = facts["km"]
    delivery = 60 + max(km - 20, 0) * 2 * 1.4
    cake = math.ceil(math.ceil(guests * 1.1) / 24) * 55
    tables = math.ceil(guests / 8)
    linen = (tables + 2) * 9 + math.ceil(guests * 1.15) * 0.35
    bar = math.ceil(adults / 45) * max(hours - 2, 0) * 26
    values = (food, drinks, staff, plates + glasses, delivery, cake, linen, bar)
    return {name: round(value, 2) for name, value in zip(LINES, values, strict=True)}


def all_rules() -> str:
    return "\n".join(LINES.values())


def order_text(case: dict) -> str:
    return "\n".join(f"{event.title()}: {order}" for event, (order, _) in case["events"].items())


def measure(case: dict, costs: dict) -> int:
    right = 0
    for event, (_, facts) in case["events"].items():
        for part, value in true_costs(facts).items():
            got = costs.get(f"{event} {part}")
            right += got is not None and abs(got - value) < 0.01
    return right


# PART 2: the rule for each part and the wedding orders

LINES = {
    "food": "FOOD: $42 per adult and $21 per child. Each vegan adult or child costs $3.50 more.",
    "drinks": "DRINKS: wine for adults only, 3 glasses each, 5 glasses to a bottle, whole "
              "bottles at $14. Soft drinks for every guest, 2 glasses each, 8 glasses to a jug, "
              "whole jugs at $6.",
    "staff": "STAFF: one waiter for every 18 guests, rounded up. Each waiter is paid $22 an "
             "hour for the first 6 hours and $33 an hour after that.",
    "hire": "HIRE: 3 plates and 4 glasses per guest, then 10% spares on each, rounded up to "
            "whole items. A plate is $0.45 and a glass is $0.30.",
    "delivery": "DELIVERY: $60 covers up to 20 km from our kitchen. Beyond that, each extra km "
                "is $1.40, charged both ways.",
    "cake": "CAKE: one slice per guest plus 10% spare, rounded up. Whole tiers of 24 slices, "
            "$55 a tier.",
    "linen": "LINEN: tables seat 8, rounded up, plus 2 service tables. A cloth is $9 per table. "
             "Napkins: guests plus 15% spare, rounded up, $0.35 each.",
    "bar": "BAR: one bartender for every 45 adults, rounded up. The bar opens 2 hours after the "
           "start and runs to the end. $26 an hour each.",
}


def event(order: str, adults: int, children: int, vegan: int, hours: float, km: float) -> tuple:
    return order, dict(adults=adults, children=children, vegan=vegan, hours=hours, km=km)


CASES = [
    {"events": {
        "dinner": event("Friday, 38 adults and 9 children, 7 vegans, 5 pm to 9 pm, at the inn, "
                        "27 km away.", 38, 9, 7, 4, 27),
        "wedding": event("Saturday. We first said 120 guests. Then 14 more adults accepted and 5 "
                         "adults dropped out. Of the first 120, 21 were children. 17 vegans. "
                         "Noon until 8.30 in the evening. The barn is 47 km away.",
                         108, 21, 17, 8.5, 47),
        "brunch": event("Sunday, the wedding adults minus the 44 who leave early, plus all 21 "
                        "children. 11 vegans. Half past nine to one. Same inn, 27 km.",
                        64, 21, 11, 3.5, 27),
    }},
    {"events": {
        "dinner": event("Friday, 24 couples and 3 children, 5 vegans, 6 pm to 11 pm, 19 km.",
                        48, 3, 5, 5, 19),
        "wedding": event("Saturday. Invites went to 46 couples. 7 couples and 2 children cannot "
                         "come. 14 children were invited on top. 9 vegans. 3 pm to 10 pm. The "
                         "hall is a 66 km round trip.", 78, 12, 9, 7, 33),
        "brunch": event("Sunday, half the wedding adults and a third of the wedding children. 6 "
                        "vegans. 10 am to half past one. 12 km.", 39, 4, 6, 3.5, 12),
    }},
]
