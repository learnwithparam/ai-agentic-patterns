"""Let the model write the sums as code, run it in a sandbox, and check it."""

import json
import re
from decimal import ROUND_FLOOR, Decimal
from fractions import Fraction

from pydantic import BaseModel

from agentic_patterns import sandbox, show
from agentic_patterns.llm import chat

MEASURE = "shares right to the cent"
BETTER = "higher"
GUARD = "check_shares"
BROKEN = "return []"
TRIES = 3
CENT = Decimal("0.01")
RULES = (
    "Rent is split equally. Power, water and gas are split by days at home. Other bills are "
    "split equally between the people named on them. First add up each person's exact share "
    "of all bills. Then round each total down to a cent. Give the cents left over, one each, "
    "to people in the order they are listed."
)


class Script(BaseModel):
    code: str


def naive(case: dict) -> dict[str, float]:
    """Ask for the figures. The model works them out itself, with room to show how."""
    reply = chat(
        f"{describe(case)}\n\nHow much does each person pay? Work it out, then end with one "
        "line per person, like Name: 12.34",
        max_tokens=4000,
    )
    names = "|".join(case["days"])
    line = rf"(?m)^[^\w\n]*({names})\b[^\d\n]*(\d[\d,]*\.\d\d)[^\d\n]*$"
    return {name: float(amount.replace(",", "")) for name, amount in re.findall(line, reply.text)}


def pattern(case: dict) -> dict[str, float]:
    prompt = (
        f"{describe(case)}\n\nWrite a Python program that works this out and prints one JSON "
        "object of name to amount. You may import only json, decimal, fractions and math."
    )
    for _ in range(TRIES):
        code = chat(prompt, schema=Script).data.code
        run = sandbox.run(code)
        problems = check_shares(run, case)
        if not problems:
            show.step("code ran and passed the check")
            return json.loads(run.output)
        show.step("rejected", problems)
        prompt += f"\nYour last program failed: {'; '.join(problems)}. Fix it."
    raise RuntimeError("no program passed the check, so no bill is sent")


def check_shares(run: sandbox.Run, case: dict) -> list[str]:
    """The guard: it must run, name everyone, and add up to the bills."""
    if not run.ok:
        return [run.error]
    try:
        shares = {name: Decimal(str(v)) for name, v in json.loads(run.output).items()}
    except (ValueError, ArithmeticError, AttributeError):
        return ["the output is not a JSON object of amounts"]
    if set(shares) != set(case["days"]):
        return [f"the names must be {sorted(case['days'])}"]
    total = sum(Decimal(amount) for _, amount, _ in case["bills"])
    if abs(sum(shares.values()) - total) >= CENT / 2:
        return [f"the shares add up to {sum(shares.values())}, the bills to {total}"]
    return []


def describe(case: dict) -> str:
    days = ", ".join(f"{name} {count}" for name, count in case["days"].items())
    bills = "\n".join(
        f"- {kind}: {amount}" + (f" (only {', '.join(names)})" if names else "")
        for kind, amount, names in case["bills"]
    )
    return f"A shared house. Days at home this month: {days}.\nBills:\n{bills}\n\n{RULES}"


def true_shares(case: dict) -> dict[str, Decimal]:
    exact = dict.fromkeys(case["days"], Fraction(0))
    for kind, amount, names in case["bills"]:
        sharing = names or list(case["days"])
        by_days = kind in ("power", "water", "gas")
        weights = {name: case["days"][name] if by_days else 1 for name in sharing}
        for name, weight in weights.items():
            exact[name] += Fraction(amount) * weight / sum(weights.values())
    floored = {
        name: (Decimal(value.numerator) / value.denominator).quantize(CENT, ROUND_FLOOR)
        for name, value in exact.items()
    }
    total = sum(Decimal(amount) for _, amount, _ in case["bills"])
    left = int((total - sum(floored.values())) / CENT)
    for name in list(floored)[:left]:
        floored[name] += CENT
    return floored


def measure(case: dict, shares: dict) -> int:
    truth = true_shares(case)
    return sum(abs(Decimal(str(shares.get(n, 0))) - value) < CENT / 2 for n, value in truth.items())


# PART 2: three months of bills

CASES = [
    {
        "days": {"Ana": 30, "Ben": 17, "Cy": 23, "Dee": 11},
        "bills": [("rent", "2150.00", []), ("power", "143.27", []), ("water", "61.80", []),
                  ("gas", "97.45", []), ("internet", "39.99", ["Ana", "Ben", "Cy"]),
                  ("cleaner", "85.00", [])],
    },
    {
        "days": {"Ana": 12, "Ben": 29, "Cy": 31, "Dee": 19},
        "bills": [("rent", "2150.00", []), ("power", "188.63", []), ("water", "57.35", []),
                  ("gas", "131.09", []), ("parking", "70.00", ["Ben", "Dee"]),
                  ("internet", "39.99", [])],
    },
    {
        "days": {"Ana": 28, "Ben": 9, "Cy": 21, "Dee": 27},
        "bills": [("rent", "2275.00", []), ("power", "119.71", []), ("water", "64.02", []),
                  ("gas", "78.88", []), ("streaming", "23.97", ["Ana", "Cy", "Dee"]),
                  ("supplies", "46.15", [])],
    },
]
