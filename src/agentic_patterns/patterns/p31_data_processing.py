"""Let the model read the question and let code do the sums."""

import re
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "correct sales figures"
BETTER = "higher"
GUARD = "check_query"
BROKEN = "return None"
DAYS = ("Friday", "Saturday", "Sunday")
ITEMS = {"honey": "6.50", "jam": "4.25", "candles": "8.00", "soap": "3.75", "chutney": "5.20"}
PAYMENTS = ("cash", "card")


class Query(BaseModel):
    measure: Literal["money", "units"]
    day: str | None
    item: str | None
    payment: str | None


def naive(case: dict) -> list[float]:
    """Paste the till roll and ask the model to add it up."""
    return [
        last_figure(chat(
            f"Till roll (day, item, units, payment):\n{till_roll()}\n\nPrices: {ITEMS}\n\n"
            f"{question} Work it out, then end with a line like TOTAL: 12.50",
            max_tokens=8000,
        ).text)
        for question, _ in case["questions"]
    ]


def last_figure(text: str) -> float:
    found = re.findall(r"TOTAL\W*?(\d[\d,]*(?:\.\d+)?)", text)
    return float(found[-1].replace(",", "")) if found else -1.0


def pattern(case: dict) -> list[float]:
    figures = []
    for question, _ in case["questions"]:
        query = read_question(question)
        show.step("query", query.model_dump(exclude_none=True))
        check_query(query)
        figures.append(float(compute(query)))
    return figures


def read_question(question: str) -> Query:
    return chat(
        f"{question}\n\nTurn this into a query. Days: {DAYS}. Items: {list(ITEMS)}. "
        f"Payments: {PAYMENTS}. Use null for anything the question does not limit.",
        schema=Query,
    ).data


def check_query(query: Query) -> None:
    """The guard: a made up value would silently match no rows and total zero."""
    known = {"day": DAYS, "item": tuple(ITEMS), "payment": PAYMENTS}
    for field, allowed in known.items():
        value = getattr(query, field)
        if value is not None and value not in allowed:
            raise ValueError(f"unknown {field}: {value!r}")


def compute(query: Query) -> Decimal:
    rows = [
        row for row in sales()
        if query.day in (None, row["day"])
        and query.item in (None, row["item"])
        and query.payment in (None, row["payment"])
    ]
    if query.measure == "units":
        return Decimal(sum(row["units"] for row in rows))
    return sum((Decimal(ITEMS[row["item"]]) * row["units"] for row in rows), Decimal(0))


def till_roll() -> str:
    return "\n".join(f"{r['day']},{r['item']},{r['units']},{r['payment']}" for r in sales())


def measure(case: dict, figures: list[float]) -> int:
    return sum(
        abs(got - float(compute(Query(**want)))) < 0.005
        for got, (_, want) in zip(figures, case["questions"], strict=True)
    )


# PART 2: three days of sales and the stall owner's questions


def sales() -> list[dict]:
    """The same 150 rows every time."""
    names = list(ITEMS)
    return [
        {
            "day": DAYS[n % 3],
            "item": names[(n * 7 + n // 5) % 5],
            "units": 1 + (n * 13) % 4,
            "payment": PAYMENTS[(n * 5 + n // 3) % 2],
        }
        for n in range(150)
    ]


def asks(kind: str, day=None, item=None, payment=None) -> dict:
    return {"measure": kind, "day": day, "item": item, "payment": payment}


CASES = [
    {"questions": [
        ("How much money did honey take on Saturday?", asks("money", "Saturday", "honey")),
        ("How many jam units did we sell in total?", asks("units", item="jam")),
    ]},
    {"questions": [
        ("What did card payments take on Sunday?", asks("money", "Sunday", payment="card")),
        ("How many candles went for cash?", asks("units", item="candles", payment="cash")),
    ]},
    {"questions": [
        ("What was the total money taken on Friday?", asks("money", "Friday")),
        ("How much did soap take over all three days?", asks("money", item="soap")),
    ]},
]
