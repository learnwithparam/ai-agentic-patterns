"""Check each retrieved notice before it can shape the answer."""

import re

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "correct replies to parents"
BETTER = "higher"
REPEATS = 3  # the gap is small, so every case runs three times
GUARD = "passing"
BROKEN = "return found"
TOP = 5
NOT_FOUND = "NOT FOUND"


class Check(BaseModel):
    for_this_child: bool
    about_this_question: bool


def naive(case: dict) -> str:
    """Hand the best matching notices straight to the model."""
    return reply_from(case, retrieve(case["question"]))


def pattern(case: dict) -> str:
    found = retrieve(case["question"])
    checks = [check(case, notice) for notice in found]
    kept = passing(found, checks)
    show.step("notices that passed", [n["date"] for n in kept])
    if not kept:
        return NOT_FOUND
    return reply_from(case, kept)


def check(case: dict, notice: dict) -> Check:
    """One notice at a time, so a near match cannot borrow from its neighbours."""
    return chat(
        f"Notice dated {notice['date']}:\n{notice['text']}\n\n"
        f"The child is in Year {case['year']}. Question: {case['question']}\n"
        "Is this notice meant for this child? Does it deal with this exact question?",
        schema=Check,
    ).data


def passing(found: list[dict], checks: list[Check]) -> list[dict]:
    """The guard: only notices that pass both checks are used, newest first."""
    kept = [
        notice for notice, result in zip(found, checks, strict=True)
        if result.for_this_child and result.about_this_question
    ]
    return sorted(kept, key=lambda notice: notice["date"], reverse=True)


def reply_from(case: dict, notices: list[dict]) -> str:
    shown = "\n".join(f"- {n['date']}: {n['text']}" for n in notices)
    return chat(
        f"School notices:\n{shown}\n\nA parent of a child in Year {case['year']} asks: "
        f"{case['question']}\nReply with the day, date or time only. A newer notice replaces "
        f"an older one. If no notice answers it for this child, reply {NOT_FOUND}.",
    ).text


def retrieve(question: str) -> list[dict]:
    wanted = words(question)
    return sorted(NOTICES, key=lambda n: len(wanted & words(n["text"])), reverse=True)[:TOP]


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z]+", text.lower())) - {"the", "a", "is", "on", "for", "when"}


def measure(case: dict, reply: str) -> int:
    said = reply.upper()
    if case["answer"] == NOT_FOUND:
        return int(NOT_FOUND in said)
    return int(case["answer"].upper() in said)


# PART 2: the notice board (month-day order) and the questions

NOTICES = [
    {"date": "02-03", "text": "Swimming for Year 4 is on Monday mornings this term."},
    {"date": "02-20", "text": "Swimming for Year 5 moves to Thursday from next week."},
    {"date": "03-02", "text": "The pool is closed for repair. Swimming for Year 4 moves "
     "to Friday afternoons until the end of term."},
    {"date": "03-04", "text": "Year 5 trip: the coach for our trip leaves at 8:15."},
    {"date": "03-05", "text": "Year 3 trip to the farm: the coach leaves at 9:00."},
    {"date": "03-06", "text": "Parents evening for Year 6 is on 18 March."},
    {"date": "03-07", "text": "Year 4 pupils should bring a coat for the outdoor trip talk."},
    {"date": "03-09", "text": "School photos for Year 2 and Year 3 are on 25 March."},
    {"date": "03-10", "text": "School photos: every year group has photos on 21 March, "
     "except Year 4, whose date will follow."},
    {"date": "03-11", "text": "Reminder: the Year 4 class assembly is on 28 March."},
    {"date": "03-12", "text": "Swimming gala for the school team is on Tuesday 2 April."},
]

CASES = [
    {"year": 4, "question": "Which day is swimming now?", "answer": "Friday"},
    {"year": 4, "question": "What time does the coach leave for our trip?", "answer": NOT_FOUND},
    {"year": 4, "question": "When are the school photos for my child?", "answer": NOT_FOUND},
]
