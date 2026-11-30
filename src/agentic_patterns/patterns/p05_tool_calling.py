"""Let the model ask for records and sums, and let code run the lookups."""

import random
import re

from agentic_patterns import show
from agentic_patterns.llm import chat, tool, tool_result

MEASURE = "questions answered correctly"
BETTER = "higher"
GUARD = "run_tool"
BROKEN = "return FUNCTIONS[call.name](**call.args)"
TURNS = 6


def naive(case: dict) -> list[str]:
    """Paste the whole courier export into the prompt and ask."""
    export = "\n".join(",".join(str(v) for v in row.values()) for row in PARCELS)
    header = ",".join(PARCELS[0])
    return [
        chat(f"Courier export ({header}):\n{export}\n\n{question}\n{ENDING}").text
        for question in case["questions"]
    ]


def pattern(case: dict) -> list[str]:
    return [ask_courier(question) for question in case["questions"]]


def ask_courier(question: str) -> str:
    """The tool loop: the model asks, code looks up, the model reads the result."""
    messages = [{"role": "user", "content": f"{question}\n{ENDING}"}]
    for _ in range(TURNS):
        reply = chat(messages=messages, tools=TOOLS)
        if not reply.tool_calls:
            return reply.text
        messages.append(reply.message)
        for call in reply.tool_calls:
            result = run_tool(call)
            show.step(f"tool {call.name}", {"asked": call.args, "got": result})
            messages.append(tool_result(call, result))
    return "no answer within the turn limit"


def run_tool(call) -> dict:
    """The guard: a wrong tool name or argument goes back as an error, not a crash."""
    if call.name not in FUNCTIONS:
        return {"error": f"there is no tool called {call.name}"}
    try:
        return FUNCTIONS[call.name](**call.args)
    except (TypeError, KeyError, ValueError) as error:
        return {"error": f"bad arguments: {error}"}


def find_parcel(parcel_id: str) -> dict:
    found = next((p for p in PARCELS if p["id"] == parcel_id.strip().upper()), None)
    return found or {"error": f"no parcel {parcel_id}"}


def totals(route: str, status: str) -> dict:
    """Code filters and adds, so no figure is guessed."""
    rows = [
        p for p in PARCELS
        if route in ("any", p["route"]) and status in ("any", p["status"])
    ]
    return {
        "parcels": len(rows),
        "cash_to_collect": round(sum(p["cash_due"] for p in rows), 2),
        "weight_kg": round(sum(p["weight_kg"] for p in rows), 1),
    }


def last_number(text: str) -> float | None:
    found = re.findall(r"ANSWER:\s*\$?\s*([\d,]+(?:\.\d+)?)", text)
    return float(found[-1].replace(",", "")) if found else None


def measure(case: dict, answers: list[str]) -> int:
    """Code works out each true number from the records and compares."""
    return sum(
        (got := last_number(text)) is not None and abs(got - truth()) < 0.05
        for truth, text in zip(case["truth"], answers, strict=True)
    )


# PART 2: the courier records, the tools and the questions

STATUSES = ["at depot", "on the van", "delivered", "failed delivery"]
ROUTES = ["R1", "R2", "R3", "R4", "R5"]


def make_parcels(count: int = 220) -> list[dict]:
    """The same records on every machine, because the seed is fixed."""
    rng = random.Random(7)
    return [
        {
            "id": f"PX-{4000 + n}",
            "route": rng.choice(ROUTES),
            "status": rng.choice(STATUSES),
            "weight_kg": round(rng.uniform(0.2, 18.0), 1),
            "cash_due": rng.choice([0, 0, 0, round(rng.uniform(5, 90), 2)]),
        }
        for n in range(count)
    ]


PARCELS = make_parcels()
FUNCTIONS = {"find_parcel": find_parcel, "totals": totals}
TOOLS = [
    tool("find_parcel", "Look up one parcel by its id.", parcel_id={"type": "string"}),
    tool(
        "totals",
        "Count parcels and add cash and weight. Use 'any' to skip a filter.",
        route={"type": "string", "enum": ["any", *ROUTES]},
        status={"type": "string", "enum": ["any", *STATUSES]},
    ),
]
ENDING = "End your reply with 'ANSWER: <number>' and nothing after it."

CASES = [
    {
        "questions": [
            "How much cash is still to collect on route R3 for parcels on the van?",
            "What does parcel PX-4137 weigh, in kg?",
        ],
        "truth": [
            lambda: totals("R3", "on the van")["cash_to_collect"],
            lambda: find_parcel("PX-4137")["weight_kg"],
        ],
    },
    {
        "questions": [
            "How many parcels had a failed delivery across all routes?",
            "What is the total weight in kg of route R5 parcels still at depot?",
        ],
        "truth": [
            lambda: totals("any", "failed delivery")["parcels"],
            lambda: totals("R5", "at depot")["weight_kg"],
        ],
    },
    {
        "questions": [
            "How much cash was on delivered parcels of route R1?",
            "How many parcels are on the van for route R2?",
        ],
        "truth": [
            lambda: totals("R1", "delivered")["cash_to_collect"],
            lambda: totals("R2", "on the van")["parcels"],
        ],
    },
]
