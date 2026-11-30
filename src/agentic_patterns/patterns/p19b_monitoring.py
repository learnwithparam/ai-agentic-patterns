"""Record every call and tool result, then let code raise the alarm from the record."""

import re

from agentic_patterns import show
from agentic_patterns.llm import chat, tool, tool_result

MEASURE = "chats judged right"
BETTER = "higher"
GUARD = "alarms"
BROKEN = "return []"
MAX_CALLS = 3
TROUBLE = ("sorry", "unable", "cannot", "can't", "couldn't", "error", "unfortunately")
MODEL_NAME = {"model": {"type": "string"}}
TOOLS = [
    tool("get_price", "Price of a phone in dollars.", **MODEL_NAME),
    tool("get_stock", "How many of a phone are in the shop.", **MODEL_NAME),
    tool("get_repair_days", "Days a repair takes for a phone.", **MODEL_NAME),
]


def helper(question: str, shop: dict, trace: list) -> str:
    """The chat helper under watch. Both versions run this same code."""
    messages = [{"role": "user", "content": question}]
    for number in range(1, 7):
        reply = chat(system=SYSTEM, messages=messages, tools=TOOLS)
        trace.append({"step": "model call", "number": number})
        if not reply.tool_calls:
            return reply.text
        messages.append(reply.message)
        for call in reply.tool_calls:
            result = look_up(shop, call.name, call.args.get("model", ""))
            trace.append({"step": call.name, "args": call.args, "result": result})
            messages.append(tool_result(call, result))
    return "Please ask at the counter."


def look_up(shop: dict, name: str, model: str) -> dict:
    wanted = model.lower().replace("the ", "")
    for known, rows in shop.items():
        if known.lower() in wanted:
            return rows.get(name, {})
    return {"error": "unknown model"}


def naive(case: dict) -> dict:
    """Log each question and answer. Flag an answer that sounds like trouble."""
    flagged = []
    for number, (question, _) in enumerate(case["chats"]):
        answer = helper(question, case["shop"], trace=[])
        show.step(f"log {number + 1}", f"{question} -> {answer}")
        if any(word in answer.lower() for word in TROUBLE):
            flagged.append(number)
    return {"flagged": flagged}


def pattern(case: dict) -> dict:
    flagged, found = [], []
    for number, (question, _) in enumerate(case["chats"]):
        trace: list = []
        answer = helper(question, case["shop"], trace)
        raised = alarms(trace, answer)
        for span in trace:
            show.step(f"chat {number + 1} {span['step']}", span.get("result", span.get("number")))
        if raised:
            flagged.append(number)
            found.append(f"chat {number + 1}: {'; '.join(raised)}")
    return {"flagged": flagged, "alarms": found}


def alarms(trace: list, answer: str) -> list[str]:
    """The guard: rules over the record of what happened, not over how the answer sounds."""
    raised, results = [], []
    for span in trace:
        if "result" not in span:
            continue
        results.append(span["result"])
        if "error" in span["result"]:
            raised.append(f"{span['step']} failed: {span['result']['error']}")
        elif not span["result"]:
            raised.append(f"{span['step']} came back empty")
    if sum(span["step"] == "model call" for span in trace) > MAX_CALLS:
        raised.append("too many model calls")
    known = {str(value) for result in results for value in result.values()}
    for price in re.findall(r"\$\s?(\d+)", answer.replace(",", "")):
        if price not in known:
            raised.append(f"price ${price} came from no tool")
    return raised


def measure(case: dict, made: dict) -> int:
    """A chat is judged right when it is flagged exactly when something broke inside."""
    return sum(
        (number in made["flagged"]) == broke for number, (_, broke) in enumerate(case["chats"])
    )


# PART 2: the shop's systems and the chats. True marks a chat where something broke inside.

SYSTEM = (
    "You are the chat helper of a phone shop. Use the tools for prices, stock and repair times. "
    "Answer in two short, friendly sentences."
)


def phone(price=None, stock=None, days=None) -> dict:
    """What each system returns. None means that system returns an empty answer."""
    return {
        "get_price": {} if price is None else price,
        "get_stock": {} if stock is None else stock,
        "get_repair_days": {} if days is None else days,
    }


FINE = phone({"dollars": 449}, {"in_shop": 6}, {"days": 2})
TIMED_OUT = {"error": "price system timed out"}

CASES = [
    {
        "shop": {"Nova 5": FINE, "Pico 2": phone({"dollars": 199}, None, {"days": 4}),
                 "Atlas X": phone(TIMED_OUT, {"in_shop": 1}, {"days": 3})},
        "chats": [
            ("What does the Nova 5 cost?", False),
            ("I cracked my Nova 5 screen. How long is a repair?", False),
            ("Do you have the Pico 2 in the shop today?", True),
            ("How much is the Atlas X?", True),
        ],
    },
    {
        "shop": {"Nova 5": FINE, "Ridge 8": phone({"dollars": 620}, {"in_shop": 0}, None),
                 "Pico 2": phone({"dollars": 199}, {"in_shop": 3}, {"days": 4})},
        "chats": [
            ("My phone fell in the sink. Can you fix a Ridge 8, and how fast?", True),
            ("Is the Ridge 8 in stock?", False),
            ("What is the price of the Orbit 1?", True),
            ("Can you match another shop's price on the Pico 2?", False),
        ],
    },
    {
        "shop": {"Nova 5": FINE, "Atlas X": phone({"dollars": 899}, TIMED_OUT, {"days": 3})},
        "chats": [
            ("How many Nova 5 phones are left?", False),
            ("Can I buy an Atlas X today? Is there one in the shop?", True),
            ("Do you sell phone cases for dogs?", False),
        ],
    },
]
