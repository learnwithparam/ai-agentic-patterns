"""Send easy work to a small model, hard work to a strong one, and cache what repeats."""

from typing import Literal

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import FAST, METER, STRONG, chat

MEASURE = "cost of each right letter in millionths of a dollar, added over trays"
BETTER = "lower"
GUARD = "needs_strong"
BROKEN = "return False"


class Ticket(BaseModel):
    desk: Literal["claims", "renewals", "billing", "complaints"]
    urgency: Literal["today", "this week", "later"]


class FirstLook(Ticket):
    hard: bool


def naive(case: dict) -> dict:
    """The safe choice: the strong model reads the whole handbook for every letter."""
    before = METER.copy()
    filed = []
    for letter, _ in case["letters"]:
        ticket = chat(letter, system=HANDBOOK, schema=Ticket, model=STRONG).data
        filed.append(note(letter, ticket, "strong model"))
    return {"filed": filed, "cost_usd": METER.minus(before).cost_usd}


def pattern(case: dict) -> dict:
    before = METER.copy()
    filed, cached = [], 0
    for letter, _ in case["letters"]:
        reply = chat(f"{HARD_RULE}\n\n{letter}", system=cached_handbook(), schema=FirstLook,
                     model=FAST)
        cached += reply.cached_tokens
        ticket, who = reply.data, "small model"
        if needs_strong(ticket):
            strong = chat(letter, system=cached_handbook(), schema=Ticket, model=STRONG)
            cached += strong.cached_tokens
            ticket, who = strong.data, "passed up to the strong model"
        filed.append(note(letter, ticket, who))
    show.step("tokens read from the cache", cached)
    return {"filed": filed, "cost_usd": METER.minus(before).cost_usd}


def cached_handbook() -> list[dict]:
    """Mark the long, unchanging block, so the provider keeps it between calls."""
    return [{"type": "text", "text": HANDBOOK, "cache_control": {"type": "ephemeral"}}]


def needs_strong(ticket: FirstLook) -> bool:
    """The guard: a hard letter does not stay with the small model."""
    return ticket.hard


def note(letter: str, ticket: Ticket, who: str) -> tuple:
    show.step(who, f"{ticket.desk}, {ticket.urgency}: {letter[:60]}")
    return (ticket.desk, ticket.urgency)


def right(case: dict, made: dict) -> int:
    return sum(got == truth for got, (_, truth) in zip(made["filed"], case["letters"], strict=True))


def measure(case: dict, made: dict) -> int:
    """What each correct filing cost. A cheap wrong answer makes this worse, not better."""
    correct = right(case, made)
    show.step("letters filed right", f"{correct} of {len(case['letters'])}")
    return round(made["cost_usd"] * 1_000_000 / max(correct, 1))


# PART 2: the broker's handbook and three trays of post

PRODUCT_NAMES = (
    "car", "home", "travel", "pet", "shop", "van", "boat", "bicycle", "phone", "landlord",
    "event", "trade tools",
)
SITUATIONS = (
    ("a new accident, theft or damage", "claims", "Ask for photos and the date it happened."),
    ("news about an open claim", "claims", "Quote the claim number in the reply."),
    ("cover that is ending or a price for next year", "renewals", "Check the end date first."),
    ("a change of address, name or item on the policy", "renewals", "Send a new schedule."),
    ("a payment, refund or direct debit question", "billing", "Never read out card numbers."),
    ("a charge taken twice or in the wrong amount", "billing", "Check the ledger before replying."),
    ("unhappiness with our service or a decision", "complaints", "Log the date it arrived."),
    ("a mention of a lawyer or the ombudsman", "complaints", "Tell a manager the same day."),
)
HANDBOOK = (
    "You file post for an insurance broker. Give one desk and one urgency.\n"
    "Urgency rules, first match wins:\n"
    "1. today: someone is hurt, a home cannot be locked or lived in, cover ends within 3 days, "
    "or a lawyer or the ombudsman is named.\n"
    "2. this week: any new loss or damage, money taken wrongly, a complaint, or cover that "
    "ends within 30 days.\n"
    "3. later: everything else.\n"
    "Desk rules: a letter with two matters goes to complaints if one is a complaint. "
    "Else it goes to the desk of the more urgent matter.\n\nDesk notes by policy:\n"
    + "\n".join(
        f"- {product} policy, {what}: {desk} desk. {tip}"
        for product in PRODUCT_NAMES
        for what, desk, tip in SITUATIONS
    )
)
HARD_RULE = (
    "Set hard to true if the letter raises more than one matter, names a lawyer or the "
    "ombudsman, or you are not sure."
)

CASES = [
    {"letters": [
        ("Someone smashed my car window overnight and took the radio.", ("claims", "this week")),
        ("Please can you tell me my pet cover price for next year? It ends in 5 months.",
         ("renewals", "later")),
        ("You took my monthly payment twice.", ("billing", "this week")),
        ("We have moved to 9 Fern Close. Please update the home policy.", ("renewals", "later")),
        ("My front door was forced and will not lock. Also you charged me twice last month.",
         ("claims", "today")),
    ]},
    {"letters": [
        ("My travel cover ends on Thursday and I fly Friday. Today is Wednesday.",
         ("renewals", "today")),
        ("Here are the photos you asked for on claim 4471.", ("claims", "later")),
        ("Nobody has rung me back in three weeks. This is poor service.",
         ("complaints", "this week")),
        ("My solicitor will write about the way you refused my boat claim.",
         ("complaints", "today")),
        ("Can I pay yearly instead of monthly from next spring?", ("billing", "later")),
    ]},
    {"letters": [
        ("A pipe burst and the kitchen ceiling is down. We cannot stay in the house.",
         ("claims", "today")),
        ("Add my new bicycle to the policy when you get a chance.", ("renewals", "later")),
        ("The van renewal is due in two weeks. Also, I am unhappy with how the last call went.",
         ("complaints", "this week")),
        ("The refund you promised has not arrived. It is no rush.", ("billing", "later")),
        ("I fell off my bicycle, broke my wrist and bent the frame.", ("claims", "today")),
    ]},
]
