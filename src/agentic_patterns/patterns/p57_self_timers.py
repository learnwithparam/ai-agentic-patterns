"""Let the agent pick the day it wakes up again, and let code wake it."""

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat
from agentic_patterns.store import open_store

MEASURE = "mistimed reminders"
BETTER = "lower"
GUARD = "still_owes"
BROKEN = "return True"
DAYS = 14
SCHEMA = "CREATE TABLE IF NOT EXISTS timers (family TEXT PRIMARY KEY, day INTEGER);"


class Today(BaseModel):
    remind: list[str]


class Timer(BaseModel):
    day: int


def naive(case: dict) -> list[tuple]:
    """A daily job: show the model the whole story and ask whom to remind today."""
    sent: list[tuple] = []
    for day in range(1, DAYS + 1):
        story = "\n".join(
            [f"Unpaid at the start: {', '.join(case['families'])}"]
            + [f"day {d}, {who} wrote: {text}" for d, who, text in case["replies"] if d <= day]
            + [f"day {d}, payment from {who}" for who, d in case["paid"].items() if d <= day]
            + [f"day {d}, reminder sent to {family}" for family, d in sent]
        )
        ask_for = "Whom do you remind today? If nobody is due, return an empty list."
        prompt = f"{RULES}\n\nToday is day {day}.\n{story}\n\n{ask_for}"
        for family in chat(prompt, schema=Today).data.remind:
            if family in case["families"]:
                send(family, day, sent)
    return sent


def pattern(case: dict) -> list[tuple]:
    timers = open_store("timers", SCHEMA)
    for family in case["families"]:
        set_timer(timers, family, SILENT_DAY)
    sent: list[tuple] = []
    for day in range(1, DAYS + 1):
        for when, family, text in case["replies"]:
            if when == day:
                set_timer(timers, family, pick_day(family, when, text))
        for family in due(timers, day):
            if still_owes(family, day, case["paid"]):
                send(family, day, sent)
            else:
                show.step("timer dropped, already paid", family)
    return sent


def pick_day(family: str, today: int, text: str) -> int:
    """The model reads one message once and says when to look again."""
    prompt = (
        f"{RULES}\n\nToday is day {today}. {family} wrote: {text}\n"
        "On which day number should we remind them?"
    )
    return chat(prompt, schema=Timer).data.day


def set_timer(timers, family: str, day: int) -> None:
    """One timer per family. A new message moves it."""
    with timers:
        timers.execute("INSERT OR REPLACE INTO timers VALUES (?, ?)", (family, day))
    show.step("timer", f"{family} on day {day}")


def due(timers, today: int) -> list[str]:
    """Take every timer that has come up, so each one fires once."""
    with timers:
        rows = timers.execute(
            "DELETE FROM timers WHERE day <= ? RETURNING family", (today,)
        ).fetchall()
    return [row["family"] for row in rows]


def still_owes(family: str, day: int, paid: dict) -> bool:
    """The guard: look at the ledger now, not when the timer was set."""
    return not (family in paid and paid[family] <= day)


def send(family: str, day: int, sent: list) -> None:
    show.step("reminder", f"{family} on day {day}")
    sent.append((family, day))


def measure(case: dict, sent: list) -> int:
    """Reminders on a wrong day, plus reminders that were due and never went."""
    missing = list(case["truth"])
    extra = 0
    for reminder in sent:
        if reminder in missing:
            missing.remove(reminder)
        else:
            extra += 1
    return extra + len(missing)


# PART 2: the rules and two fortnights at a dance school

SILENT_DAY = 7

RULES = (
    "You chase unpaid class fees for a dance school. Day 1 is a Monday, so day 8 is a Monday too. "
    "Send at most one reminder to a family for each message they send. "
    "If they name a day they will pay, remind them on the day after that day. "
    "If they name no day, remind them 3 days after their message. "
    "A family that never writes gets one reminder on day 7. "
    "Never remind a family that has paid."
)

CASES = [
    {
        "families": ["Okafor", "Lind", "Moreau", "Tanaka", "Silva"],
        "replies": [
            (2, "Okafor", "Sorry! My pay lands this Friday, I will sort it then."),
            (3, "Lind", "We are away. I can pay next Tuesday."),
            (3, "Moreau", "Can you give me a little while?"),
            (4, "Tanaka", "I sent it by bank today, it can take until Monday."),
        ],
        "paid": {"Tanaka": 8, "Moreau": 12},
        # Okafor: Friday is day 5. Lind: next Tuesday is day 9. Tanaka paid, so no reminder.
        "truth": [("Okafor", 6), ("Moreau", 6), ("Lind", 10), ("Silva", 7)],
    },
    {
        "families": ["Haddad", "Novak", "Ibrahim", "Berg", "Costa"],
        "replies": [
            (1, "Haddad", "I will drop the cash in on Thursday."),
            (2, "Novak", "Money is tight. Day 11 works for me."),
            (5, "Ibrahim", "Will pay in a week from today."),
            (6, "Berg", "Oh, I forgot. Give me a few days."),
        ],
        "paid": {"Haddad": 4},
        # Haddad paid on day 4. Novak: day 11. Ibrahim: day 5 plus 7 is day 12.
        "truth": [("Novak", 12), ("Ibrahim", 13), ("Berg", 9), ("Costa", 7)],
    },
]
