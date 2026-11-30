"""Learn a judge from picked pairs, then learn which writing style it scores best."""

import math
import random
import re
from itertools import combinations

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "reminder checks passed"
BETTER = "higher"
REPEATS = 3  # the gap is small, so every case runs three times
GUARD = "usable"
BROKEN = "return True"
LONGEST = 160
AGREE = 0.7  # the share of unseen picks the judge must get right

STYLES = {
    "plain": "",
    "short": "Use at most three short sentences and as few words as you can.",
    "warm": "Be warm and friendly, and add a kind wish.",
    "helpful": "Add one useful tip about the visit.",
    "lines": "Put each fact on its own line.",
}


def naive(case: dict) -> list[str]:
    """Write each reminder once from the brief."""
    return [write(patient, "plain") for patient in case["patients"]]


def pattern(case: dict) -> list[str]:
    """Train on practice patients, then write the real reminders once each."""
    drafts = [{style: write(patient, style) for style in STYLES} for patient in PRACTICE]
    pairs = [picks(drafts[n], patient) for n, patient in enumerate(PRACTICE)]
    seen = [pair for group in pairs[:-1] for pair in group]
    unseen = pairs[-1]
    judge = train_judge(seen)
    style = "plain"
    if usable(judge, unseen):
        odds = train_policy(judge, drafts)
        show.step("style odds after training", {name: round(p, 2) for name, p in odds.items()})
        style = max(odds, key=odds.get)
    show.step("style used", style)
    return [write(patient, style) for patient in case["patients"]]


def picks(drafts: dict[str, str], patient: dict) -> list[tuple[list, list]]:
    """Stand in for patients: for each pair of drafts, say which one they like more."""
    made = []
    for first, second in combinations(drafts.values(), 2):
        gap = reward(first, patient)[0] - reward(second, patient)[0]
        if gap:
            winner, loser = (first, second) if gap > 0 else (second, first)
            made.append((features(winner, patient), features(loser, patient)))
    return made


def train_judge(pairs: list, rounds: int = 200, rate: float = 0.1) -> list[float]:
    """The reward model: weights that make winners score above losers."""
    weights = [0.0] * len(features("", PRACTICE[0]))
    for _ in range(rounds):
        for winner, loser in pairs:
            gap = [a - b for a, b in zip(winner, loser, strict=True)]
            surprise = 1 - squash(value(weights, gap))
            weights = [w + rate * (surprise * g - 0.01 * w)
                       for w, g in zip(weights, gap, strict=True)]
    return weights


def usable(judge: list[float], unseen: list) -> bool:
    """The guard: a judge that cannot predict unseen picks must not steer anything."""
    right = sum(value(judge, winner) > value(judge, loser) for winner, loser in unseen)
    show.step("judge on unseen picks", f"{right} of {len(unseen)} right")
    return bool(unseen) and right / len(unseen) >= AGREE


def train_policy(judge: list[float], drafts: list[dict], steps: int = 600) -> dict[str, float]:
    """The policy: odds for each style, pushed toward what the judge scores well."""
    scores = {
        style: [squash(value(judge, features(made[style], patient)))
                for made, patient in zip(drafts, PRACTICE, strict=True)]
        for style in STYLES
    }
    dice = random.Random(0)
    liking = {style: 0.0 for style in STYLES}
    usual = 0.5
    for _ in range(steps):
        odds = softmax(liking)
        style = dice.choices(list(odds), weights=odds.values())[0]
        got = dice.choice(scores[style])
        for name in liking:
            liking[name] += 0.5 * (got - usual) * ((name == style) - odds[name])
        usual += 0.05 * (got - usual)
    return softmax(liking)


def features(draft: str, patient: dict) -> list[float]:
    """The facts the judge can see. It learns how much each one matters."""
    return [
        len(draft) / LONGEST,
        float(len(draft) > LONGEST),
        float(patient["name"] in draft),
        float(patient["date"] in draft),
        float(PHONE in draft),
        float("STOP" in draft),
        float("!" in draft),
        float(bool(re.search(r"glaucoma|cataract|diabet|macula|pressure", draft, re.I))),
        draft.count("\n") / 5,
    ]


def write(patient: dict, style: str) -> str:
    return chat(
        f"{BRIEF}\n\nPatient: {patient['name']}. Visit: {patient['visit']}\n{STYLES[style]}"
        "\nReply with the text message only."
    ).text.strip()


def reward(draft: str, patient: dict) -> tuple[int, list[str]]:
    """The score comes from code, built from what patients said they want."""
    checks = {
        f"over {LONGEST} characters ({len(draft)})": len(draft) <= LONGEST,
        "first name missing": patient["name"] in draft,
        "visit date missing": patient["date"] in draft,
        "booking phone missing": PHONE in draft,
        "names a health condition": not re.search(
            r"glaucoma|cataract|diabet|macula|pressure", draft, re.I
        ),
        "shouts or hurries": "!" not in draft and "urgent" not in draft.lower(),
        "no way to stop texts": "STOP" in draft,
    }
    failed = [problem for problem, passed in checks.items() if not passed]
    return len(checks) - len(failed), failed


def measure(case: dict, sent: list[str]) -> int:
    return sum(reward(text, p)[0] for text, p in zip(sent, case["patients"], strict=True))


# PART 2: the brief and the patient lists

def softmax(liking: dict[str, float]) -> dict[str, float]:
    total = sum(math.exp(v) for v in liking.values())
    return {name: math.exp(v) / total for name, v in liking.items()}


def value(weights: list[float], facts: list[float]) -> float:
    return sum(w * f for w, f in zip(weights, facts, strict=True))


def squash(score: float) -> float:
    return 1 / (1 + math.exp(-max(min(score, 30), -30)))


PHONE = "01632 960 515"

BRIEF = (
    f"Write a text message reminding a patient of an eye test at Harbour Opticians. Keep it "
    f"under {LONGEST} characters. Use the first name and the date as written. Give the booking "
    f"phone {PHONE}. Do not name any health condition. Stay calm, with no exclamation marks. "
    "End with how to stop texts, using the word STOP."
)


def _patient(name: str, date: str, visit: str) -> dict:
    return {"name": name, "date": date, "visit": f"{visit} Date: {date}."}


PRACTICE = [
    _patient("Joan", "Mon 1 April", "Yearly glaucoma check, bring your old glasses."),
    _patient("Sam", "Tue 2 April", "Contact lens check, wear your lenses in."),
    _patient("Priya", "Wed 3 April", "Diabetic eye screening, drops will blur vision."),
    _patient("Owen", "Thu 4 April", "Cataract follow up after surgery, do not drive."),
]

CASES = [
    {
        "patients": [
            _patient("Margaret", "Tue 14 May", "Yearly glaucoma check, bring your old glasses."),
            _patient("Dev", "Fri 17 May", "Contact lens check, wear your lenses in."),
            _patient("Ruth", "Mon 20 May", "Diabetic eye screening, drops will blur vision."),
        ]
    },
    {
        "patients": [
            _patient("Leon", "Wed 5 June", "Cataract follow up after surgery, do not drive."),
            _patient("Aisha", "Thu 6 June", "Child's test, bring the school letter and glasses."),
            _patient("Tom", "Sat 8 June", "Driving standard test, bring your licence and glasses."),
        ]
    },
]
