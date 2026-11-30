"""Let the model search again until the facts it needs are in front of it."""

import math
import re

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat, tool, tool_result

MEASURE = "correct warranty answers"
BETTER = "higher"
GUARD = "may_search"
BROKEN = "return True"
TOP = 3
MAX_SEARCHES = 5
SEARCH = tool("search", "Search the warranty files.", query={"type": "string"})
RULES = (
    "Answer how many years of cover apply. A sheet may point to a plan, and a plan may "
    "point to a rider. Reply with the number of years, then one short reason."
)


class Answer(BaseModel):
    years: int
    reason: str


def naive(case: dict) -> str:
    """Search once with the question, then answer from what came back."""
    found = "\n".join(search(case["question"]))
    reply = chat(f"{RULES}\n\nFiles:\n{found}\n\nQuestion: {case['question']}", schema=Answer)
    return f"{reply.data.years} years. {reply.data.reason}"


def pattern(case: dict) -> str:
    """The model reads what it found and decides what to search next."""
    messages = [{"role": "user", "content": f"{RULES}\n\nQuestion: {case['question']}\n"
                 "Search as often as you need before you answer."}]
    seen: set[str] = set()
    for _ in range(MAX_SEARCHES + 2):
        reply = chat(messages=messages, tools=[SEARCH])
        if not reply.tool_calls:
            return reply.text
        messages.append(reply.message)
        for call in reply.tool_calls:
            query = call.args["query"]
            if may_search(query, seen):
                seen.add(query.lower())
                show.step("search", query)
                content = "\n".join(search(query))
            else:
                content = "No more searches for that. Answer now, or say you cannot find it."
            messages.append(tool_result(call, content))
    return "I could not find the cover. A person should check."


def may_search(query: str, seen: set[str]) -> bool:
    """The guard: no repeat searches and a fixed budget, so the loop always ends."""
    return len(seen) < MAX_SEARCHES and query.lower() not in seen


def search(query: str) -> list[str]:
    """Rank files by the rare words they share with the query."""
    wanted = words(query)
    counts = {w: sum(w in words(text) for text in FILES) for w in wanted}

    def score(text: str) -> float:
        return sum(math.log(1 + len(FILES) / counts[w]) for w in wanted & words(text))

    ranked = sorted(FILES, key=score, reverse=True)
    return [text for text in ranked[:TOP] if score(text) > 0]


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower())) - {"the", "a", "is", "of", "on", "my"}


def measure(case: dict, answer: str) -> int:
    """The first number in the answer must be the true number of years."""
    found = re.search(r"\d+", answer)
    return int(bool(found) and int(found.group()) == case["years"])


# PART 2: product sheets, cover plans and riders

SHEETS = [
    "Product sheet: Coldspring 40 fridge. Sold with a steel door. Cover plan K3 applies.",
    "Product sheet: Coldspring 60 fridge. Sold with a glass shelf. Cover plan K5 applies.",
    "Product sheet: Whirlwind 7 washer. Sold with a quiet drum. Cover plan K2 applies.",
    "Product sheet: Whirlwind 9 washer. Sold with a large drum. Cover plan K6 applies.",
    "Product sheet: Emberline 2 oven. Sold with two trays. Cover plan K4 applies.",
    "Product sheet: Emberline 5 oven. Sold with a fan. Cover plan K7 applies.",
]
PLANS = [
    "Cover plan K2: general parts 2 years. For the motor, see rider R4.",
    "Cover plan K3: general parts 2 years. For the compressor, see rider R7.",
    "Cover plan K4: general parts 1 year. For the heating element, see rider R2.",
    "Cover plan K5: general parts 3 years. For the compressor, see rider R9.",
    "Cover plan K6: general parts 2 years. For the motor, see rider R6.",
    "Cover plan K7: general parts 1 year. For the heating element, see rider R8.",
]
RIDERS = [
    "Rider R2: the heating element is covered for 4 years.",
    "Rider R4: the motor is covered for 8 years.",
    "Rider R6: the motor is covered for 10 years.",
    "Rider R7: the compressor is covered for 7 years.",
    "Rider R8: the heating element is covered for 3 years.",
    "Rider R9: the compressor is covered for 12 years.",
]
NOTES = [
    "Note: a compressor fault often sounds like a loud hum from the fridge.",
    "Note: washer motor repairs are booked on weekdays only.",
    "Note: oven heating element spares ship from the north depot.",
    "Note: keep your receipt for every warranty claim on a fridge, washer or oven.",
]
FILES = SHEETS + PLANS + RIDERS + NOTES

CASES = [
    {"question": "How long is the compressor covered on my Coldspring 40 fridge?", "years": 7},
    {"question": "How long is the motor covered on my Whirlwind 9 washer?", "years": 10},
    {"question": "How long is the heating element covered on my Emberline 5 oven?", "years": 3},
]
