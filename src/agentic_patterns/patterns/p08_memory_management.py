"""Keep the facts that matter after the old messages leave the window."""

from typing import Literal

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "wrong dishes in the answer"
BETTER = "lower"
GUARD = "keep_allergies"
BROKEN = "return set(new)"
WINDOW = 4
ALLERGENS = ("peanut", "tree nut", "dairy", "gluten", "shellfish", "egg", "sesame", "fish")
Allergen = Literal["peanut", "tree nut", "dairy", "gluten", "shellfish", "egg", "sesame", "fish"]


class Found(BaseModel):
    allergens: list[Allergen]


class Dishes(BaseModel):
    safe: list[str]


def naive(case: dict) -> list[str]:
    """Send only the newest messages, so the cost stays flat."""
    return answer(case["chat"][-WINDOW:], notes="")


def pattern(case: dict) -> list[str]:
    allergies: set[str] = set()
    recent: list[str] = []
    for message in case["chat"]:
        recent.append(message)
        if len(recent) > WINDOW:
            # Read the old messages once, before they are dropped.
            leaving, recent = recent[:-WINDOW // 2], recent[-WINDOW // 2:]
            allergies = keep_allergies(allergies, read_allergies(leaving))
            show.step("noted from old messages", sorted(allergies))
    notes = f"Allergies noted earlier: {', '.join(sorted(allergies)) or 'none'}."
    return answer(recent, notes)


def read_allergies(messages: list[str]) -> set[str]:
    reply = chat(
        "Which food allergies does the guest say they or their party have in these messages? "
        "Return an empty list if none are said.\n\n" + "\n".join(messages),
        schema=Found,
    )
    return set(reply.data.allergens)


def keep_allergies(old: set[str], new: set[str]) -> set[str]:
    """The guard: a later reading can add an allergy but never remove one."""
    return set(old) | set(new)


def answer(messages: list[str], notes: str) -> list[str]:
    chat_text = "\n".join(messages)
    reply = chat(
        f"{menu_text()}\n\n{notes}\n\nChat with the guest:\n{chat_text}\n\n"
        "List every dish on the menu that is safe for this table to order.",
        schema=Dishes,
    )
    return sorted(reply.data.safe)


def menu_text() -> str:
    lines = [f"- {dish}: contains {', '.join(sorted(has)) or 'no listed allergen'}"
             for dish, has in MENU.items()]
    return "Menu:\n" + "\n".join(lines)


def safe_dishes(allergies: set[str]) -> set[str]:
    return {dish for dish, has in MENU.items() if not has & allergies}


def measure(case: dict, listed: list[str]) -> int:
    """Unsafe dishes offered plus safe dishes left out."""
    return len(safe_dishes(case["allergies"]) ^ set(listed))


# PART 2: the menu and the chats

MENU = {
    "satay skewers": {"peanut"},
    "prawn linguine": {"shellfish", "gluten"},
    "walnut salad": {"tree nut", "dairy"},
    "sesame noodles": {"sesame", "gluten"},
    "grilled sea bass": {"fish"},
    "mushroom risotto": {"dairy"},
    "lamb chops": set(),
    "vegetable soup": set(),
    "chicken burger": {"gluten", "egg"},
    "chocolate mousse": {"dairy", "egg"},
    "fruit sorbet": set(),
    "pesto gnocchi": {"tree nut", "gluten", "dairy"},
}

CASES = [
    {
        "chat": [
            "Guest: Hi, a table for four on Friday please.",
            "Guest: One thing first. My daughter has a bad peanut allergy.",
            "Host: Noted. What time suits you?",
            "Guest: Seven would be good. Also I cannot have dairy.",
            "Host: Seven is fine. Anything else?",
            "Guest: Is there parking near the door?",
            "Host: Yes, six spaces behind the building.",
            "Guest: Great. We may be ten minutes late.",
            "Host: No problem, we hold tables for a while.",
            "Guest: Can we sit by the window?",
            "Host: I have put you by the window.",
            "Guest: So what can we order tonight?",
        ],
        "allergies": {"peanut", "dairy"},
    },
    {
        "chat": [
            "Guest: Booking for two on Saturday. I have a shellfish allergy.",
            "Host: Thank you. Lunch or dinner?",
            "Guest: Dinner. It is our anniversary.",
            "Host: Lovely. Shall we add a candle?",
            "Guest: Yes please. My partner cannot eat gluten.",
            "Host: Noted. Any preference on the table?",
            "Guest: Somewhere quiet.",
            "Host: The back corner is free.",
            "Guest: Do you take cards?",
            "Host: Cards and cash are both fine.",
            "Guest: Which dishes can we choose from?",
        ],
        "allergies": {"shellfish", "gluten"},
    },
    {
        "chat": [
            "Guest: Table for six on Sunday. My son reacts badly to tree nuts.",
            "Host: Got it. Will you need a high chair?",
            "Guest: One high chair please.",
            "Host: Done. Anyone celebrating?",
            "Guest: My mother turns seventy.",
            "Host: Happy birthday to her.",
            "Guest: Can we bring a cake?",
            "Host: Yes, we will keep it cold for you.",
            "Guest: My brother is joining and he cannot have egg.",
            "Host: Noted, no egg for him.",
            "Guest: What can all of us share?",
        ],
        "allergies": {"tree nut", "egg"},
    },
]
