"""Store current facts apart from the dated events that happened."""

import re
from typing import Literal

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "correct answers about the pet"
BETTER = "higher"
GUARD = "update_fact"
BROKEN = "facts[name] = (value, date)"
BUDGET = 500
FactName = Literal["food", "vet", "weight in kg"]
EventKind = Literal["ear infection", "vaccination", "grooming"]


class Fact(BaseModel):
    note_date: str
    name: FactName
    value: str


class Event(BaseModel):
    note_date: str
    kind: EventKind


class Sorted(BaseModel):
    facts: list[Fact]
    events: list[Event]


def naive(case: dict) -> list[str]:
    """One pile of notes. Fetch the ones that share words with the question."""
    return [ask(question, search(case["notes"], question)) for question, _ in case["questions"]]


def pattern(case: dict) -> list[str]:
    facts: dict[str, tuple[str, str]] = {}
    events: set[tuple[str, str]] = set()
    for start in range(0, len(case["notes"]), 5):
        found = sort_notes(case["notes"][start:start + 5])
        for fact in found.facts:
            update_fact(facts, fact.name, fact.value, fact.note_date)
        events |= {(event.note_date, event.kind) for event in found.events}
    memory = describe(facts, events)
    show.step("memory", memory)
    return [ask(question, memory) for question, _ in case["questions"]]


def sort_notes(notes: list[tuple[str, str]]) -> Sorted:
    shown = "\n".join(f"{date}: {text}" for date, text in notes)
    return chat(
        f"{shown}\n\nSort these notes. A fact is something true until it changes. An event "
        "happened once on that date. Copy each note date. List each thing once. Give the "
        "value of a fact in a few words. Skip plans and chat.",
        schema=Sorted,
    ).data


def update_fact(facts: dict, name: str, value: str, date: str) -> None:
    """The guard: an older note read late never replaces a newer fact."""
    if name not in facts or date >= facts[name][1]:
        facts[name] = (value, date)


def describe(facts: dict, events: set[tuple[str, str]]) -> str:
    """Code counts the events, so the model does not have to."""
    lines = [f"Current {name}: {value}" for name, (value, _) in sorted(facts.items())]
    for kind in sorted({kind for _, kind in events}):
        dates = sorted(date for date, found in events if found == kind)
        lines.append(f"{kind}: {len(dates)} times: {', '.join(dates)}")
    return "\n".join(lines)[:BUDGET]


def search(notes: list[tuple[str, str]], question: str) -> str:
    """Best matching notes, up to the same size as the sorted memory may be."""
    wanted = words(question)
    ranked = sorted(notes, key=lambda n: len(wanted & words(n[1])), reverse=True)
    kept = ""
    for date, text in ranked:
        line = f"{date}: {text}\n"
        if len(kept) + len(line) > BUDGET:
            break
        kept += line
    return kept


def words(text: str) -> set[str]:
    found = re.findall(r"[a-z]+", text.lower())
    return {w.rstrip("s") for w in found} - {"the", "a", "is", "ha", "how", "what", "did"}


def ask(question: str, memory: str) -> str:
    return chat(
        f"What we know:\n{memory}\n\nQuestion: {question}\nAnswer in a few words."
    ).text


def measure(case: dict, answers: list[str]) -> int:
    return sum(
        bool(re.search(want, got, re.I))
        for got, (_, want) in zip(answers, case["questions"], strict=True)
    )


# PART 2: a year of notes from the front desk

BISCUIT = [
    ("2025-01-10", "Owner says Biscuit eats Oat Crunch food and has done since a puppy."),
    ("2025-01-10", "Biscuit's vet is Dr Shah at Mill Lane. Weight today 11 kg."),
    ("2025-02-14", "Biscuit came in with an ear infection. Drops given."),
    ("2025-03-03", "Booster vaccination done today. Owner asked about food prices."),
    ("2025-04-18", "Full grooming today. Biscuit did not like the dryer."),
    ("2025-05-22", "Second ear infection this spring. Owner worried about the garden pond."),
    ("2025-06-30", "We moved Biscuit to Lamb and Rice meals after itchy skin."),
    ("2025-07-15", "Grooming again, a short summer cut. Owner brought treats for staff."),
    ("2025-08-09", "Ear infection once more. Cleaned and sent home with drops."),
    ("2025-09-12", "Dr Shah has retired. From now on Dr Brook looks after Biscuit."),
    ("2025-10-01", "Scales show Biscuit at 13 kg. Owner will cut down treats."),
    ("2025-11-20", "Yearly vaccination given. Biscuit was calm."),
    ("2025-12-05", "Owner changed dinner to Ocean Mix because lamb ran out everywhere."),
]

CASES = [
    {"notes": BISCUIT, "questions": [
        ("What food does Biscuit eat now?", "ocean"),
        ("How many ear infections has Biscuit had?", r"\b(3|three)\b"),
    ]},
    {"notes": BISCUIT, "questions": [
        ("Who is Biscuit's vet now?", "brook"),
        ("When was the last grooming?", r"07-15|15 jul|jul\w* 15"),
    ]},
    {"notes": BISCUIT, "questions": [
        ("What does Biscuit weigh at the latest check, in kg?", r"\b13\b"),
        ("What does Biscuit have for meals these days?", "ocean"),
    ]},
]
