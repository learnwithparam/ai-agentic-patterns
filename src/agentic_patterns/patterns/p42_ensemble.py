"""Ask several times from different angles, and charge only when most agree."""

from collections import Counter
from typing import Literal

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "wrong grades sent to the renter"
BETTER = "lower"
GUARD = "winner"
BROKEN = "return votes[0]"
HELD = "ask a person"


class Grade(BaseModel):
    grade: Literal["A", "B", "C", "D"]


def naive(case: dict) -> list[str]:
    """One grader, one look."""
    return [grade_once(note, "") for note, _ in case["returns"]]


def pattern(case: dict) -> list[str]:
    grades = []
    for note, _ in case["returns"]:
        votes = [grade_once(note, angle) for angle in ANGLES]
        grade = winner(votes)
        show.step(f"votes {' '.join(votes)}", grade)
        grades.append(grade)
    return grades


def grade_once(note: str, angle: str) -> str:
    return chat(f"{RULES}\n{angle}\n\nReturn note:\n{note}", schema=Grade).data.grade


def winner(votes: list[str]) -> str:
    """The guard: without enough votes for one grade, a person decides."""
    grade, count = Counter(votes).most_common(1)[0]
    return grade if count >= NEEDED else HELD


def measure(case: dict, grades: list[str]) -> int:
    """A held case is not a wrong grade. A grade that differs from the truth is."""
    return sum(
        got not in (truth, HELD)
        for (_, truth), got in zip(case["returns"], grades, strict=True)
    )


# PART 2: the rule book, the three angles and the return notes

NEEDED = 3

RULES = (
    "Grade a rental car on return. Use only damage that is new since pickup.\n"
    "A: no new damage. Dirt and normal tyre wear are not damage.\n"
    "B: only light marks. Each scratch is under 2.5 cm, or a scuff does not go through paint.\n"
    "C: a scratch of 2.5 cm or more, a dent under 5 cm, a chip in glass under 1 cm, or a "
    "burn or tear inside under 2 cm.\n"
    "D: a dent of 5 cm or more, glass damage of 1 cm or more or any crack, a missing part, or "
    "a burn or tear of 2 cm or more.\n"
    "The worst new damage sets the grade. One inch is 2.54 cm. 10 mm is 1 cm."
)

ANGLES = [
    "First list what was already there at pickup and cross it out. Then grade.",
    "First turn every size into cm. Then test D, then C, then B.",
    "Check each damage on its own against the rule book, then take the worst.",
]

CASES = [
    {"returns": [
        ("Pickup sheet: dent on rear door, 6 cm. Return: same rear door dent, plus a 2 cm "
         "scratch by the handle.", "B"),
        ("Return: scratch on front bumper, one inch long. Interior muddy.", "C"),
        ("Return: windscreen has a 9 mm stone chip. Pickup sheet lists nothing.", "C"),
        ("Return: tyres worn evenly, boot sandy, nothing else.", "A"),
    ]},
    {"returns": [
        ("Return: hairline crack in the left mirror glass, about 4 mm.", "D"),
        ("Pickup sheet: seat burn 1 cm. Return: that burn now measures 2.5 cm.", "D"),
        ("Return: roof dent of 1.9 inches. Nothing at pickup.", "C"),
        ("Return: black scuff on bumper that wiped off with a cloth.", "A"),
    ]},
    {"returns": [
        ("Return: parcel shelf is not in the car. It was ticked as present at pickup.", "D"),
        ("Pickup sheet: 3 cm scratch, driver door. Return: 3 cm scratch, driver door, and a "
         "scuff on the sill that has not gone through the paint.", "B"),
        ("Return: tear in the back seat, 18 mm.", "C"),
        ("Return: two scratches on the boot lid, 2 cm and 2.3 cm.", "B"),
    ]},
]
