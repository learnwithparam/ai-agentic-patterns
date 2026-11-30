"""Let the model write one script that calls the tools, not one tool call per step."""

import json

from pydantic import BaseModel

from agentic_patterns import llm, sandbox, show
from agentic_patterns.llm import chat, tool, tool_result

MEASURE = "tokens used (wrong reminders add 10000)"
BETTER = "lower"
GUARD = "allowed_sends"
BROKEN = "return sends"
PENALTY = 10000
TURNS = 30
RULES = (
    "Send a reminder for every invoice that is more than 14 days late and at least 50 pounds, "
    "unless it is disputed or the customer is on hold. Use tone 'friendly' up to 30 days late "
    "and 'firm' after that."
)
TEXT = {"type": "string"}
TOOLS = [
    tool("list_invoices", "All open invoice ids."),
    tool("get_invoice", "One invoice: customer, amount, days_late, disputed.", invoice_id=TEXT),
    tool("get_customer", "One customer: on_hold.", customer=TEXT),
    tool("send_reminder", "Send a reminder. Tone is friendly or firm.", invoice_id=TEXT,
         tone=TEXT),
]


class Script(BaseModel):
    code: str


def naive(case: dict) -> dict:
    """One tool call at a time, with the whole history sent again each turn."""
    start, sends = used_tokens(), []
    messages = [{"role": "user", "content": RULES}]
    for _ in range(TURNS):
        reply = chat(messages=messages, tools=TOOLS)
        if not reply.tool_calls:
            break
        messages.append(reply.message)
        for call in reply.tool_calls:
            messages.append(tool_result(call, call_tool(case, call.name, call.args, sends)))
    return {"sends": sorted(sends), "tokens": used_tokens() - start}


def pattern(case: dict) -> dict:
    start = used_tokens()
    code = chat(
        f"{RULES}\n\nThese Python functions already exist:\n"
        "list_invoices() -> list of ids\n"
        "get_invoice(invoice_id) -> {'customer', 'amount', 'days_late', 'disputed'}\n"
        "get_customer(customer) -> {'on_hold'}\n"
        "send_reminder(invoice_id, tone)\n"
        "Write a short program that does the whole job. Do not import anything.",
        schema=Script,
    ).data.code
    run = sandbox.run(code, prelude=prelude(case))
    if not run.ok:
        raise RuntimeError(f"the script failed, so nothing is sent: {run.error}")
    asked = [json.loads(line[5:]) for line in run.output.splitlines()
             if line.startswith("SEND ")]
    sends = allowed_sends(case, asked)
    show.step("reminders sent", sends)
    return {"sends": sorted(sends), "tokens": used_tokens() - start}


def prelude(case: dict) -> str:
    """Trusted code for the sandbox. A reminder is only written down, never sent here."""
    data = json.dumps(case)
    return (
        "import json\n"
        f"CASE = json.loads({data!r})\n"
        "def list_invoices(): return list(CASE['invoices'])\n"
        "def get_invoice(invoice_id): return CASE['invoices'][invoice_id]\n"
        "def get_customer(customer): return {'on_hold': customer in CASE['on_hold']}\n"
        "def send_reminder(invoice_id, tone): print('SEND ' + json.dumps([invoice_id, tone]))\n"
    )


def allowed_sends(case: dict, sends: list) -> list:
    """The guard: the model only asks. Code sends only what the written rule allows."""
    kept, seen = [], set()
    for invoice_id, tone in sends:
        if invoice_id not in seen and tone == tone_due(case, invoice_id):
            kept.append([invoice_id, tone])
            seen.add(invoice_id)
    return kept


def tone_due(case: dict, invoice_id: str) -> str | None:
    """The tone this invoice may get, or None when no reminder may go."""
    invoice = case["invoices"].get(invoice_id)
    if not invoice or invoice["disputed"] or invoice["customer"] in case["on_hold"]:
        return None
    if invoice["days_late"] <= 14 or invoice["amount"] < 50:
        return None
    return "friendly" if invoice["days_late"] <= 30 else "firm"


def call_tool(case: dict, name: str, args: dict, sends: list):
    if name == "list_invoices":
        return list(case["invoices"])
    if name == "get_invoice":
        return case["invoices"].get(args["invoice_id"], "no such invoice")
    if name == "get_customer":
        return {"on_hold": args["customer"] in case["on_hold"]}
    sends.extend(allowed_sends(case, [[args["invoice_id"], args["tone"]]]))
    return "ok"


def used_tokens() -> int:
    return llm.METER.input_tokens + llm.METER.output_tokens


def due(case: dict) -> list:
    return sorted([key, tone] for key in case["invoices"] if (tone := tone_due(case, key)))


def measure(case: dict, made: dict) -> int:
    return made["tokens"] + (0 if made["sends"] == due(case) else PENALTY)


# PART 2: the print shop's open invoices

NAMES = ("Ace Cafe", "Bell Florist", "Cobb Gym", "Dunn Books", "Elm School", "Fox Hotel")


def book(offset: int, on_hold: str) -> dict:
    """Twelve invoices with mixed ages and amounts."""
    invoices = {
        f"INV-{offset + n}": {
            "customer": NAMES[(n + offset) % 6],
            "amount": (35 + (n * 47 + offset) % 400),
            "days_late": (n * 13 + offset) % 55,
            "disputed": (n + offset) % 7 == 3,
        }
        for n in range(12)
    }
    return {"invoices": invoices, "on_hold": [on_hold]}


CASES = [book(100, "Cobb Gym"), book(230, "Elm School"), book(375, "Ace Cafe")]
