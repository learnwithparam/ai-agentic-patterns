"""Try each order in a pretend shop first, and send only the one that did best."""

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "dollars lost to waste and missed sales"
BETTER = "lower"
GUARD = "best_order"
BROKEN = "return tried[-1][1]"
ROUNDS = 4


class Order(BaseModel):
    stems_each_day: list[int]


def naive(case: dict) -> list[int]:
    """Ask for the order and send it."""
    return chat(brief(case), schema=Order).data.stems_each_day


def pattern(case: dict) -> list[int]:
    prompt = brief(case)
    tried: list[tuple[float, list[int]]] = []
    for round_number in range(1, ROUNDS + 1):
        order = chat(prompt, schema=Order).data.stems_each_day
        lost, report = simulate(case, order, case["forecast"])
        show.step(f"pretend run {round_number}, dollars lost", lost)
        tried.append((lost, order))
        prompt = (
            f"{brief(case)}\n\nYou tried {order}. In a pretend week it lost ${lost}:\n{report}\n"
            "Suggest a better order."
        )
    return best_order(tried)


def best_order(tried: list) -> list[int]:
    """The guard: the order that lost the least in the pretend week, not the last one."""
    return min(tried, key=lambda pair: pair[0])[1]


def simulate(case: dict, order: list[int], demand: list[int]) -> tuple[float, str]:
    """A model of the shop: stems arrive each morning, age, sell oldest first, and die."""
    stock: list[list[int]] = []  # each entry is [stems, days left]
    waste = missed = 0
    report = []
    for day, wanted in enumerate(demand):
        arriving = order[day] if day < len(order) else 0
        room = case["cooler"] - sum(stems for stems, _ in stock)
        kept = max(min(arriving, room), 0)
        thrown = max(arriving - kept, 0)
        stock.append([kept, case["life"]])
        need = wanted
        for batch in stock:
            sold = min(batch[0], need)
            batch[0] -= sold
            need -= sold
        for batch in stock:
            batch[1] -= 1
        died = sum(stems for stems, days in stock if days == 0)
        stock = [batch for batch in stock if batch[1] > 0 and batch[0] > 0]
        waste += died + thrown
        missed += need
        report.append(f"day {day + 1}: demand {wanted}, short {need}, binned {died + thrown}")
    waste += sum(stems for stems, _ in stock)
    cost = waste * case["cost"] + missed * (case["price"] - case["cost"])
    return round(cost, 2), "\n".join(report)


def brief(case: dict) -> str:
    return (
        "You order roses for a florist for seven days. Give the stems to be delivered each "
        f"morning, seven numbers. A stem costs ${case['cost']} and sells for ${case['price']}. "
        f"A stem lasts {case['life']} days including the day it arrives, then it is binned. The "
        f"oldest stems sell first. The cooler holds {case['cooler']} stems, and extra stems are "
        "binned. Stems left after day seven are binned. "
        f"Expected demand per day: {case['forecast']}."
    )


def measure(case: dict, order: list[int]) -> float:
    """The week that really happened, which differs a little from the forecast."""
    return simulate(case, order, case["actual"])[0]


# PART 2: three weeks

CASES = [
    {"cost": 1.2, "price": 3.5, "life": 3, "cooler": 120,
     "forecast": [30, 25, 40, 55, 150, 90, 20], "actual": [28, 27, 43, 52, 141, 96, 18]},
    {"cost": 1.5, "price": 4.0, "life": 2, "cooler": 100,
     "forecast": [20, 60, 35, 15, 80, 140, 45], "actual": [22, 55, 38, 17, 77, 132, 49]},
    {"cost": 0.9, "price": 3.0, "life": 4, "cooler": 90,
     "forecast": [45, 10, 70, 30, 30, 120, 60], "actual": [41, 12, 73, 33, 28, 114, 63]},
]
