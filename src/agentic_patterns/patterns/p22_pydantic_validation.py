"""Check each record with typed rules, and send the exact errors back."""

import datetime as dt
import json
from typing import Literal

from pydantic import BaseModel, Field, ValidationError, model_validator

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "booking records fully correct"
BETTER = "higher"
GUARD = "record_errors"
BROKEN = "return []"
TRIES = 3


class Booking(BaseModel):
    guest: str
    arrive: dt.date
    arrive_weekday: Literal[
        "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"
    ]
    leave: dt.date
    nights: int = Field(ge=1, le=21)
    people: int = Field(ge=1)
    ages_under_18: list[int]
    adults: int = Field(ge=1)
    children: int = Field(ge=0)
    room: Literal["double", "twin", "family"]

    @model_validator(mode="after")
    def dates_agree(self):
        if self.arrive.strftime("%A") != self.arrive_weekday:
            raise ValueError(f"{self.arrive} is a {self.arrive:%A}, not {self.arrive_weekday}")
        if (self.leave - self.arrive).days != self.nights:
            raise ValueError("nights does not match the two dates")
        if self.arrive <= TODAY:
            raise ValueError("arrive must be after today")
        young = sum(age < 16 for age in self.ages_under_18)
        if self.children != young:
            raise ValueError(f"children must be {young}, the ages under 16")
        if self.adults + self.children != self.people:
            raise ValueError("adults plus children must equal people")
        if self.children and self.room != "family":
            raise ValueError("children need the family room")
        return self


def naive(case: dict) -> list[dict]:
    """Ask for JSON and trust whatever parses."""
    return [parse(chat(prompt_for(email)).text) for email in case["emails"]]


def pattern(case: dict) -> list[dict]:
    return [read_booking(email) for email in case["emails"]]


def read_booking(email: str) -> dict:
    """Ask, check, and send the errors back until the record passes."""
    prompt = prompt_for(email)
    for _ in range(TRIES):
        record = parse(chat(prompt).text)
        errors = record_errors(record)
        if not errors:
            return record
        show.step("record rejected", errors)
        prompt += f"\n\nYour last record {json.dumps(record)} was rejected: {errors}. Fix it."
    return {"needs_a_person": email}


def record_errors(record: dict) -> list[str]:
    """The guard: the typed model says exactly what is wrong."""
    try:
        Booking.model_validate(record)
    except ValidationError as error:
        return [f"{'.'.join(map(str, e['loc'])) or 'record'}: {e['msg']}" for e in error.errors()]
    return []


def parse(text: str) -> dict:
    """Take the object between the first and last brace."""
    try:
        found = json.loads(text[text.index("{"): text.rindex("}") + 1])
    except ValueError:
        return {}
    return found if isinstance(found, dict) else {}


def prompt_for(email: str) -> str:
    return f"{RULES}\n\nEmail:\n{email}"


def measure(case: dict, records: list[dict]) -> int:
    """A record counts only when every field equals the truth."""
    right = 0
    for truth, record in zip(case["truth"], records, strict=True):
        arrive, nights, adults, children, room = truth
        wanted = {"arrive": arrive, "nights": nights, "adults": adults, "children": children,
                  "room": room, "leave": str(dt.date.fromisoformat(arrive) + dt.timedelta(nights))}
        right += not record_errors(record) and all(
            str(record.get(key)) == str(value) for key, value in wanted.items()
        )
    return right


# PART 2: the rules given to both versions, and the booking emails

TODAY = dt.date(2026, 3, 2)

RULES = (
    "You read booking emails for a guest house. Today is Monday 2026-03-02.\n"
    "Reply with one JSON object only, with these keys: guest (name), arrive (YYYY-MM-DD), "
    "arrive_weekday (full English name), leave (YYYY-MM-DD), nights (number), people (number of "
    "guests), ages_under_18 (list of the ages given that are under 18, else empty), "
    "adults (number, 16 and over), children (number, under 16), "
    "room (double, twin or family).\n"
    "Anyone bringing a child gets the family room. Two friends who want separate beds get a "
    "twin. 'Friday week' means the Friday after the coming Friday."
)

CASES = [
    {
        "emails": [
            "Hi, it's Priya Nair. We'd love to come Friday week for three nights, me, my "
            "husband and our daughter who is six.",
            "Tom Okafor here. Two of us (old mates, separate beds please) arriving on the "
            "last Thursday of March, leaving the following Monday.",
            "Could you book Lena Fischer from the 14th of April to the 19th? Just me and my "
            "partner, one bed.",
        ],
        "truth": [
            ("2026-03-13", 3, 2, 1, "family"),
            ("2026-03-26", 4, 2, 0, "twin"),
            ("2026-04-14", 5, 2, 0, "double"),
        ],
    },
    {
        "emails": [
            "Sam Reid. The second Saturday in May, one week. My wife, me, and our boys of 9 "
            "and 17.",
            "Please hold a room for Ines Costa the Wednesday after Easter Sunday (April 5th), "
            "two nights, her and her mum, two beds.",
            "Ahmed Saleh, arriving three weeks from today, staying until that Friday, me and "
            "my fiancee.",
        ],
        "truth": [
            ("2026-05-09", 7, 3, 1, "family"),
            ("2026-04-08", 2, 2, 0, "twin"),
            ("2026-03-23", 4, 2, 0, "double"),
        ],
    },
    {
        "emails": [
            "Maya Levi here. We said the 20th of June but make it the day after, still "
            "leaving on the 25th. Two adults, one double bed.",
            "Joe Marsh, last weekend of April, Friday to Sunday, me, my partner and the "
            "baby.",
            "Nora Quinn. Arriving the Thursday five weeks after this coming Thursday, for nine "
            "nights. Me, Dad, and the twins who are 15, plus my brother who just turned 16.",
            "Raj Iyer here, the second Tuesday of July for twelve nights. Four of us: two "
            "grown-ups, a 17 year old and a 3 year old.",
            "Bea Lund. The last Friday of May until the second Monday of June. Just my sister "
            "and me, separate beds.",
        ],
        "truth": [
            ("2026-06-21", 4, 2, 0, "double"),
            ("2026-04-24", 2, 2, 1, "family"),
            ("2026-04-09", 9, 3, 2, "family"),
            ("2026-07-14", 12, 3, 1, "family"),
            ("2026-05-29", 10, 2, 0, "twin"),
        ],
    },
]
