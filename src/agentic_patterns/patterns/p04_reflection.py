"""Have the model review its own draft against each rule, then rewrite it."""

import re

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "house rules followed"
BETTER = "higher"
GUARD = "to_fix"
BROKEN = "return []"
ROUNDS = 2


class Verdict(BaseModel):
    rule: int
    evidence: str
    passed: bool


class Review(BaseModel):
    verdicts: list[Verdict]


def naive(case: dict) -> str:
    """Ask once, with every rule in the prompt."""
    return chat(brief(case)).text


def pattern(case: dict) -> str:
    draft = chat(brief(case)).text
    judged: list[tuple[int, str]] = []
    for round_number in range(1, ROUNDS + 2):
        failed = to_fix(review(case, draft))
        judged.append((len(failed), draft))
        show.step(f"review {round_number}, rules to fix", failed or "none")
        if not failed or round_number > ROUNDS:
            break
        draft = rewrite(case, draft, failed)
    # A rewrite can make things worse. Keep the draft with the fewest failed rules.
    return min(reversed(judged), key=lambda pair: pair[0])[1]


def review(case: dict, draft: str) -> Review:
    """A second request that only judges. It does not write."""
    return chat(
        "Check this job ad against each rule. Be strict. For each rule, first quote the words "
        "that matter (count words or lines where the rule asks), then say if it passed.\n\n"
        f"Rules:\n{numbered(case)}\n\nAd:\n{draft}",
        schema=Review,
    ).data


def to_fix(review: Review) -> list[tuple[int, str]]:
    """The guard: a rule the review failed, or skipped, still needs work."""
    seen = {verdict.rule: verdict for verdict in review.verdicts}
    return [
        (number, seen[number].evidence if number in seen else "the review skipped this rule")
        for number in range(1, len(RULES) + 1)
        if number not in seen or not seen[number].passed
    ]


def rewrite(case: dict, draft: str, failed: list[tuple[int, str]]) -> str:
    notes = "\n".join(f"Rule {number}: {why}" for number, why in failed)
    return chat(
        f"{brief(case)}\n\nYour last draft:\n{draft}\n\nA review found problems:\n{notes}\n\n"
        "Fix them and keep every other rule. Reply with the ad only."
    ).text


def brief(case: dict) -> str:
    return (
        f"Write a job ad. Role: {case['title']}. Place: {case['place']}. Hours: {case['hours']}. "
        f"Pay: {case['pay']}.\n\nHouse rules:\n{numbered(case)}\n\nReply with the ad only."
    )


def numbered(case: dict) -> str:
    return "\n".join(f"{n}. {text.format(**case)}" for n, (text, _) in enumerate(RULES, 1))


def measure(case: dict, ad: str) -> int:
    """How many of the ten rules the final ad follows, checked by code."""
    lines = [line.strip().replace("**", "") for line in ad.strip().splitlines() if line.strip()]
    return sum(bool(check(case, lines)) for _, check in RULES)


# PART 2: the house rules, each with its own code check, and the roles


def words(lines: list[str]) -> list[str]:
    return re.findall(r"[a-z0-9$'-]+", " ".join(lines).lower())


def bullets(lines: list[str]) -> list[str]:
    return [line[2:] for line in lines if line.startswith("- ")]


def sentences(lines: list[str]) -> list[str]:
    return [s for line in lines for s in re.split(r"(?<=[.!?])\s+", line.removeprefix("- ")) if s]


BANNED = ("passionate", "rockstar", "fast-paced", "team player", "energetic", "young", "dynamic",
          "enthusiastic", "join")

RULES = [
    ('The first line is exactly "Job: {title}".',
     lambda case, lines: lines[:1] == [f"Job: {case['title']}"]),
    ("The whole ad is 90 to 120 words.", lambda case, lines: 90 <= len(words(lines)) <= 120),
    ('Never use the words "we", "our" or "us".',
     lambda case, lines: not {"we", "our", "us", "we're", "we'll"} & set(words(lines))),
    ('Exactly four lines start with "- ".', lambda case, lines: len(bullets(lines)) == 4),
    ('Each of those four lines starts with "You will".',
     lambda case, lines: bool(bullets(lines))
     and all(b.startswith("You will") for b in bullets(lines))),
    ('State the pay exactly as "{pay}".', lambda case, lines: case["pay"] in " ".join(lines)),
    ("No exclamation marks.", lambda case, lines: "!" not in " ".join(lines)),
    (f"Never use these: {', '.join(BANNED)}.",
     lambda case, lines: not any(w in " ".join(lines).lower() for w in BANNED)),
    ('The last line is exactly "Apply by {closes}."',
     lambda case, lines: lines[-1:] == [f"Apply by {case['closes']}."]),
    ("No sentence is longer than 12 words.",
     lambda case, lines: all(len(s.split()) <= 12 for s in sentences(lines))),
]

CASES = [
    {"title": "Weekend Baker", "place": "a corner bakery", "hours": "Saturday and Sunday",
     "pay": "$19 an hour", "closes": "Friday"},
    {"title": "Van Driver", "place": "a furniture charity", "hours": "four days a week",
     "pay": "$34,500 a year", "closes": "the end of the month"},
    {"title": "Library Assistant", "place": "a town library", "hours": "20 hours a week",
     "pay": "$21 an hour", "closes": "Monday"},
]
