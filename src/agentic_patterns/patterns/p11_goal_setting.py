"""Write each goal as a check in code, then draft until every check passes."""

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "goals met"
BETTER = "higher"
GUARD = "unmet_goals"
BROKEN = "return {}"
ROUNDS = 4


class Session(BaseModel):
    day: int
    topic: str
    hours: float


class StudyPlan(BaseModel):
    sessions: list[Session]


def naive(case: dict) -> list[dict]:
    """One request with all the wishes in it."""
    return draft(brief(case))


def pattern(case: dict) -> list[dict]:
    prompt = brief(case)
    best: tuple[int, list[dict]] = (99, [])
    for round_number in range(1, ROUNDS + 1):
        sessions = draft(prompt)
        unmet = unmet_goals(case, sessions)
        show.step(f"round {round_number}, goals not met", unmet or "none")
        if len(unmet) < best[0]:
            best = (len(unmet), sessions)
        if not unmet:
            break
        notes = "\n".join(f"- {name}: {why}" for name, why in unmet.items())
        prompt = f"{brief(case)}\n\nYour last plan: {sessions}\nIt missed these goals:\n{notes}"
    return best[1]


def draft(prompt: str) -> list[dict]:
    return [s.model_dump() for s in chat(prompt, schema=StudyPlan).data.sessions]


def unmet_goals(case: dict, sessions: list[dict]) -> dict[str, str]:
    """The guard: each goal is a test with a clear yes or no. Returns what failed."""
    shifts = case["shifts"]
    hours = {day: 0.0 for day in range(1, len(shifts) + 1)}
    topics = {topic: 0.0 for topic in case["topics"]}
    for s in sessions:
        hours[s["day"]] = hours.get(s["day"], 0) + s["hours"]
        topics[s["topic"]] = topics.get(s["topic"], 0) + s["hours"]
    kind = {day: shifts[day - 1] for day in range(1, len(shifts) + 1)}
    found = {}
    short = {t: f"{topics[t]} of {n} hours" for t, n in case["topics"].items() if topics[t] < n}
    if short:
        found["enough hours per topic"] = str(short)
    if bad := [d for d, h in hours.items() if h and kind.get(d) in ("night", None)]:
        found["no study on night shift days"] = f"days {bad}"
    if bad := [d for d, h in hours.items() if h and kind.get(d - 1) == "night"]:
        found["rest the day after a night shift"] = f"days {bad}"
    if bad := [d for d, h in hours.items() if kind.get(d) == "day" and h > 1.5]:
        found["at most 1.5 hours on a day shift"] = f"days {bad}"
    if bad := [d for d, h in hours.items() if h > 3]:
        found["at most 3 hours on any day"] = f"days {bad}"
    for start in range(1, len(shifts) + 1, 7):
        free = sum(not hours[d] for d in range(start, start + 7) if kind[d] == "off")
        if not free:
            found["one study free day off each week"] = f"week starting day {start}"
    mock = [s for s in sessions if s["topic"] == "mock exam"]
    if not any(s["hours"] >= 2 and s["day"] > len(shifts) - 4 for s in mock):
        found["a mock exam of 2 hours or more in the last 4 days"] = "none found"
    return found


def brief(case: dict) -> str:
    days = ", ".join(f"day {n} {shift}" for n, shift in enumerate(case["shifts"], 1))
    topics = ", ".join(f"{topic}: {n} hours" for topic, n in case["topics"].items())
    return f"{RULES}\nShifts: {days}.\nTopics: {topics}."


def measure(case: dict, sessions: list[dict]) -> int:
    """Seven goals. Count those the final plan meets."""
    return GOALS - len(unmet_goals(case, sessions))


# PART 2: the goals in words and the shift rotas

GOALS = 7

RULES = (
    "Plan study sessions for a nurse over 14 days. Every goal must hold:\n"
    "1. Each topic gets at least its hours.\n"
    "2. No study on a night shift day.\n"
    "3. No study on the day after a night shift.\n"
    "4. At most 1.5 hours on a day shift day.\n"
    "5. At most 3 hours on any day.\n"
    "6. In each week (days 1-7 and 8-14) at least one day off has no study.\n"
    "7. One session with topic 'mock exam' of at least 2 hours falls in days 11 to 14.\n"
    "Use the topic names exactly as written. Shifts are day, night or off."
)


def rota(text: str) -> list[str]:
    return [{"d": "day", "n": "night", "o": "off"}[c] for c in text]


CASES = [
    {"shifts": rota("ddnnooddddnooo"),
     "topics": {"pharmacology": 6, "dosage sums": 4, "wound care": 3, "ethics": 2,
                "mock exam": 2}},
    {"shifts": rota("nnooddnooddnoo"),
     "topics": {"cardiac": 5, "respiratory": 4, "infection control": 3, "mock exam": 2}},
    {"shifts": rota("dddoonnoddnnoo"),
     "topics": {"paediatrics": 4, "mental health": 3, "emergency care": 3, "mock exam": 2}},
]
