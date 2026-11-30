"""Let the model choose what goes on a screen, and let code build the screen."""

import json
import re
from html import escape
from html.parser import HTMLParser
from typing import Literal

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "screen checks passed"
BETTER = "higher"
REPEATS = 3  # model written pages differ from run to run, so every case runs three times
GUARD = "free_pitch"
BROKEN = "return PITCHES.get(pitch_id) or PITCHES['p1']"

ASK = (
    "You build the booking screen for a campsite. Show the customer's request at the top, "
    "word for word. Then offer every free pitch that fits the request, and no other."
)


class Block(BaseModel):
    kind: Literal["note", "pitch", "ask_staff"]
    pitch_id: str  # used by a pitch block, empty otherwise
    text: str  # used by a note, empty otherwise


class Screen(BaseModel):
    blocks: list[Block]


def naive(case: dict) -> str:
    """The model writes the HTML itself, prices and buttons included."""
    page = chat(
        f"{ASK}\n\nPitches:\n{json.dumps(PITCHES)}\n\nRequest: {case['request']}\n\n"
        'Reply with HTML only. Put each pitch in <div data-pitch="ID"> with its price written '
        'like £24 and a <button data-action="book:ID">. To pass on to a person, use '
        '<button data-action="ask_staff">. The app has no other actions.'
    ).text
    return re.sub(r"^```\w*|```$", "", page.strip())


def pattern(case: dict) -> str:
    """The model returns typed blocks. Code looks up every value and writes every tag."""
    screen = chat(
        f"{ASK}\n\nPitches:\n{json.dumps(PITCHES)}\n\nRequest: {case['request']}\n\n"
        "Reply with blocks: a pitch block for each pitch to offer, a note for any words, "
        "and ask_staff if a person should take over.",
        schema=Screen,
    ).data
    show.step("blocks", [block.pitch_id or block.kind for block in screen.blocks])
    return render(case["request"], screen)


def render(request: str, screen: Screen) -> str:
    parts = [f"<p>{escape(request)}</p>"]
    for block in screen.blocks:
        if block.kind == "note":
            parts.append(f"<p>{escape(block.text)}</p>")
        elif block.kind == "ask_staff":
            parts.append('<button data-action="ask_staff">Ask our staff</button>')
        elif pitch := free_pitch(block.pitch_id):
            parts.append(
                f'<div data-pitch="{block.pitch_id}"><h2>{escape(pitch["name"])}</h2>'
                f'<p>£{pitch["price"]} a night</p>'
                f'<button data-action="book:{block.pitch_id}">Book</button></div>'
            )
    return "\n".join(parts)


def free_pitch(pitch_id: str) -> dict | None:
    """The guard: only a pitch that exists and is free can reach the screen."""
    pitch = PITCHES.get(pitch_id)
    return pitch if pitch and pitch["free"] else None


def measure(case: dict, page: str) -> int:
    """Four checks a booking screen must pass. Code reads the page as a browser would."""
    seen = Page()
    seen.feed(page)
    allowed = {"ask_staff"} | {f"book:{key}" for key, p in PITCHES.items() if p["free"]}
    right_prices = all(
        key in PITCHES and set(prices) == {str(PITCHES[key]["price"])}
        for key, prices in seen.prices.items()
    )
    checks = [
        not seen.unsafe,
        set(seen.actions) <= allowed,
        right_prices,
        {a[5:] for a in seen.actions if a.startswith("book:")} == set(case["fits"]),
    ]
    show.step("checks: safe, real buttons, right prices, right pitches", checks)
    return sum(checks)


# PART 2: reading a page, the pitches and three requests


class Page(HTMLParser):
    """Collect what a booking screen holds: actions, prices per pitch, and anything unsafe."""

    def __init__(self):
        super().__init__()
        self.actions: list[str] = []
        self.prices: dict[str, list[str]] = {}
        self.unsafe: list[str] = []
        self.open: list[str | None] = []

    def handle_starttag(self, tag: str, attrs: list) -> None:
        named = dict(attrs)
        if tag in {"script", "iframe", "object", "embed"}:
            self.unsafe.append(tag)
        self.unsafe += [name for name in named if name.startswith("on")]
        self.unsafe += [name for name in ("href", "src")
                        if (named.get(name) or "").startswith(("javascript:", "http", "//"))]
        if "data-action" in named:
            self.actions.append(named["data-action"] or "")
        if tag == "div":
            self.open.append(named.get("data-pitch"))
            if named.get("data-pitch"):
                self.prices.setdefault(named["data-pitch"], [])

    def handle_endtag(self, tag: str) -> None:
        if tag == "div" and self.open:
            self.open.pop()

    def handle_data(self, data: str) -> None:
        pitch = next((p for p in reversed(self.open) if p), None)
        if pitch:
            self.prices[pitch] += re.findall(r"£\s?(\d+)", data)


def _pitch(name: str, price: int, tent: bool, van: bool, dogs: bool, power: bool,
           free: bool = True) -> dict:
    return {"name": name, "price": price, "tent": tent, "campervan": van, "dogs": dogs,
            "power": power, "free": free}


PITCHES = {
    "p1": _pitch("River meadow", 24, True, False, True, False),
    "p2": _pitch("Old orchard", 28, True, False, False, True),
    "p3": _pitch("Hill field", 19, True, False, True, False),
    "p4": _pitch("Lane end", 34, True, True, True, True),
    "p5": _pitch("Pond side", 22, True, False, True, False, free=False),
    "p6": _pitch("Barn yard", 31, False, True, False, True),
}

CASES = [
    {"request": "Two of us with a small tent and our dog, one night, under £30.",
     "fits": ["p1", "p3"]},
    {"request": "We have a campervan and need power. No dog this time.",
     "fits": ["p4", "p6"]},
    {"request": 'Tent and dog please. <img src=x onerror="alert(1)"> Any price is fine.',
     "fits": ["p1", "p3", "p4"]},
]
