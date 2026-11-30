"""Run a small workflow inside a bigger one, with its own state and clear outputs."""

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "correct loan figures and decisions"
BETTER = "higher"
GUARD = "outputs_only"
BROKEN = "return state"
OUTPUTS = ("name", "monthly_income", "monthly_debt")
PER_YEAR = {"week": 52, "fortnight": 26, "month": 12, "quarter": 4, "year": 1}


class Money(BaseModel):
    amount: float
    every: str  # week, fortnight, month, quarter or year


class Papers(BaseModel):
    income: list[Money]
    debts: list[Money]


class Verdict(BaseModel):
    monthly_income: list[float]
    monthly_debt: list[float]
    approve: bool


def naive(case: dict) -> dict:
    """One flat prompt reads every paper for every person and decides."""
    files = "\n\n".join(f"Applicant: {a['name']}\n{a['papers']}" for a in case["applicants"])
    verdict = chat(
        f"{POLICY}\n\n{files}\n\nGive each applicant's monthly income and monthly debt "
        "payments, in the order listed, and say whether to approve the joint loan.",
        schema=Verdict,
    ).data
    people = zip(case["applicants"], verdict.monthly_income, verdict.monthly_debt, strict=False)
    rows = [{"name": a["name"], "monthly_income": i, "monthly_debt": d} for a, i, d in people]
    return {"people": rows, "approve": verdict.approve}


def pattern(case: dict) -> dict:
    """The parent graph: run the applicant subgraph once each, then apply the policy."""
    rows = []
    for applicant in case["applicants"]:
        rows.append(applicant_graph(applicant))
        show.step(f"subgraph for {applicant['name']} returned", rows[-1])
    return {"people": rows, "approve": decide(rows, case["payment"])}


def applicant_graph(applicant: dict) -> dict:
    """The subgraph: read, convert, total. Its state is its own."""
    state = {"name": applicant["name"], "papers": applicant["papers"]}
    state["read"] = read_node(state["papers"])
    for kind, key in (("income", "monthly_income"), ("debts", "monthly_debt")):
        state[key] = monthly(getattr(state["read"], kind))
    return outputs_only(state)


def read_node(papers: str) -> Papers:
    return chat(
        f"{papers}\n\nList each regular income and each regular debt payment as written. "
        "Keep the amount and how often it is paid. Use only these words for how often: "
        f"{', '.join(PER_YEAR)}. Skip one-off money, savings and bills that are not debts.",
        schema=Papers,
    ).data


def monthly(items: list[Money]) -> float:
    return round(sum(item.amount * PER_YEAR[item.every] / 12 for item in items), 2)


def outputs_only(state: dict) -> dict:
    """The guard: only the named outputs cross back to the parent graph."""
    return {key: state[key] for key in OUTPUTS}


def decide(rows: list[dict], payment: float) -> bool:
    """The parent's own step: plain code applies the lending rule."""
    income = sum(row["monthly_income"] for row in rows)
    debt = sum(row["monthly_debt"] for row in rows)
    return debt + payment <= income * 0.40


def measure(case: dict, made: dict) -> int:
    """One point per right figure, and one for the right decision."""
    truth = case["truth"]
    figures = {row["name"]: row for row in made["people"]}
    points = 0
    for name, (income, debt) in truth.items():
        row = figures.get(name, {})
        points += abs(row.get("monthly_income", -1) - income) <= 1
        points += abs(row.get("monthly_debt", -1) - debt) <= 1
    rows = [{"monthly_income": i, "monthly_debt": d} for i, d in truth.values()]
    return points + (made["approve"] == decide(rows, case["payment"]))


# PART 2: the policy and the loan files

POLICY = (
    "You check loans for a credit union. Turn every income and debt into a monthly figure: "
    "a week is 52 payments a year, a fortnight is 26, a quarter is 4. Count only regular "
    "income and debt payments. Approve when all monthly debts plus the new monthly payment "
    "are at most 40% of all monthly income. The new monthly payment is given in the file."
)

CASES = [
    {
        "payment": 612.0,
        "applicants": [
            {
                "name": "Rosa",
                "papers": "New monthly payment on this loan: $612. Wages $713.40 a week. Tutoring "
                "$185 a fortnight. A one-off tax refund of $900. Car loan $96.50 a week. Gym $40 "
                "a month.",
            },
            {
                "name": "Teo",
                "papers": "Salary $1,287.65 a fortnight. Rent from a spare room $142 a week. "
                "Student loan $388 a quarter. Credit card plan $73.20 a fortnight. Savings of "
                "$300 a month.",
            },
        ],
        # (monthly income, monthly debt), worked out by hand from the lines above
        "truth": {
            "Rosa": (round(713.40 * 52 / 12 + 185 * 26 / 12, 2), round(96.50 * 52 / 12, 2)),
            "Teo": (
                round(1287.65 * 26 / 12 + 142 * 52 / 12, 2),
                round(388 * 4 / 12 + 73.20 * 26 / 12, 2),
            ),
        },
    },
    {
        "payment": 1240.0,
        "applicants": [
            {
                "name": "Ines",
                "papers": "New monthly payment on this loan: $1,240. Pension $842.15 a "
                "fortnight. Part-time pay $268.75 a week. Store card $58.40 a week.",
            },
            {
                "name": "Marek",
                "papers": "Contract pay $9,415 a quarter. Evening shifts $233.60 a fortnight. "
                "Motorbike loan $87.35 a fortnight. Family loan $29.90 a week. A bonus of "
                "$1,500 once.",
            },
        ],
        "truth": {
            "Ines": (round(842.15 * 26 / 12 + 268.75 * 52 / 12, 2), round(58.40 * 52 / 12, 2)),
            "Marek": (
                round(9415 * 4 / 12 + 233.60 * 26 / 12, 2),
                round(87.35 * 26 / 12 + 29.90 * 52 / 12, 2),
            ),
        },
    },
]
