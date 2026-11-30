"""Look at the totals first, open the area that moved, and stop when the fall is explained."""

import random
import re

from agentic_patterns import show
from agentic_patterns.llm import chat, tool, tool_result

MEASURE = "true causes found"
BETTER = "higher"
REPEATS = 3  # the gap is small, so every case runs three times
GUARD = "explained_share"
BROKEN = "return 1.0"
ENOUGH = 0.7
TURNS = 10


def naive(case: dict) -> str:
    """Hand over both months of records and ask why."""
    return chat(f"{books_as_text(case)}\n\n{QUESTION}", max_tokens=6000).text


def pattern(case: dict) -> str:
    """Explore with tools. Code refuses a report that leaves most of the fall unexplained."""
    messages = [{"role": "user", "content": f"{QUESTION}\nStart with the overview tool."}]
    opened: list[str] = []
    for _ in range(TURNS):
        reply = chat(messages=messages, tools=TOOLS)
        messages.append(reply.message)
        for call in reply.tool_calls:
            area = call.args.get("area", "overview")
            opened.append(area)
            result = overview(case) if call.name == "overview" else lines_in(case, area)
            show.step("looked at", area)
            messages.append(tool_result(call, result))
        if reply.tool_calls:
            continue
        share = explained_share(case, opened)
        if share >= ENOUGH:
            return reply.text
        show.step("report held back", f"areas opened explain {share:.0%} of the fall")
        messages.append({"role": "user", "content": "The areas you opened explain only "
                         f"{share:.0%} of the fall. Open more areas, then report again."})
    raise RuntimeError("the cause was never explained, so no report is sent")


def explained_share(case: dict, opened: list[str]) -> float:
    """The guard: how much of the profit fall sits in areas that were really opened."""
    fall = -sum(change(case, line) for line in case["books"])
    seen = {line for line in case["books"] if case["books"][line][0] in opened}
    return sum(max(-change(case, line), 0) for line in seen) / fall


def change(case: dict, line: str) -> float:
    """How much this line moved profit from last month to this month."""
    _, before, after = case["books"][line]
    return round(after - before, 2)


def overview(case: dict) -> dict:
    areas: dict[str, float] = {}
    for line, (area, _, _) in case["books"].items():
        areas[area] = round(areas.get(area, 0) + change(case, line), 2)
    return {"profit_change_by_area": areas}


def lines_in(case: dict, area: str) -> dict:
    return {
        line: {"last_month": before, "this_month": after, "profit_change": change(case, line)}
        for line, (name, before, after) in case["books"].items() if name == area
    }


def books_as_text(case: dict) -> str:
    """The same records as rows. Money in is positive, money out is negative."""
    rows = [f"{area},{line},{before:.2f},{after:.2f}"
            for line, (area, before, after) in case["books"].items()]
    return "area,line,last_month,this_month\n" + "\n".join(rows)


def top_causes(case: dict) -> list[str]:
    return sorted(case["books"], key=lambda line: change(case, line))[:3]


def measure(case: dict, report: str) -> int:
    """A cause counts when its line is named as a CAUSE with the right amount."""
    claims = re.findall(r"CAUSE:\s*(.+?)\s*=\s*-?\$?\s*([\d,]+(?:\.\d+)?)", report)
    found = {name.strip(" *.").lower(): float(amount.replace(",", "")) for name, amount in claims}
    return sum(
        abs(found.get(line.lower(), 0) + change(case, line)) <= 1 for line in top_causes(case)
    )


# PART 2: the cafe books and the question

QUESTION = (
    "A cafe business with four branches made less profit this month than last. Money in is "
    "positive and money out is negative. Name the three lines that cost the most profit. "
    "End with three lines like:\n"
    "CAUSE: <line name exactly> = <profit lost as a positive number>"
)

TOOLS = [
    tool("overview", "Profit change for each area."),
    tool("lines", "Every line inside one area.", area={"type": "string"}),
]

AREAS = {
    "sales": ["espresso", "flat white", "filter", "tea", "juice", "toast", "granola",
              "sandwiches", "soup", "cakes", "cookies", "catering"],
    "ingredients": ["coffee beans", "dairy", "oat drink", "bread", "produce", "eggs",
                    "bakery items", "dry goods", "syrups", "packaging"],
    "staff": ["barista wages", "kitchen wages", "weekend cover", "overtime", "holiday pay",
              "agency cover"],
    "premises": ["rent", "power", "gas", "water", "repairs", "cleaning", "insurance",
                 "waste collection"],
    "other": ["card fees", "software", "marketing", "bank charges", "spoilage",
              "delivery app fees"],
}


BRANCHES = ["Harbour", "Station", "Market", "Park"]


def make_books(seed: int, shocks: dict) -> dict:
    """Four branches, every line in each. Small noise, plus the planted causes."""
    rng = random.Random(seed)
    books = {}
    for branch in BRANCHES:
        for area, lines in AREAS.items():
            for line in lines:
                size = rng.uniform(900, 6000) if area == "sales" else -rng.uniform(150, 2500)
                before = round(size, 2)
                name = f"{branch} {line}"
                after = round(before + rng.uniform(-60, 75) - shocks.get(name, 0), 2)
                books[name] = (f"{branch} {area}", before, after)
    return books


CASES = [
    {"books": make_books(3, {"Harbour overtime": 940, "Station dairy": 610,
                             "Market catering": 780})},
    {"books": make_books(11, {"Park power": 520, "Park spoilage": 455,
                              "Station sandwiches": 870})},
    {"books": make_books(29, {"Market agency cover": 690, "Harbour delivery app fees": 430,
                              "Park repairs": 760})},
]
