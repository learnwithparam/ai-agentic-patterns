"""Score each draft, feed the score back, and keep the winners as examples."""

import re

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "reminder checks passed"
BETTER = "higher"
REPEATS = 3  # the gap is small, so every case runs three times
GUARD = "keep_best"
BROKEN = "return new"
LONGEST = 160
ROUNDS = 4


def naive(case: dict) -> list[str]:
    """Write each reminder once from the brief."""
    return [write(patient, examples=[], feedback="") for patient in case["patients"]]


def pattern(case: dict) -> list[str]:
    examples: list[str] = []
    sent = []
    for patient in case["patients"]:
        best, feedback = "", ""
        for turn in range(1, ROUNDS + 1):
            draft = write(patient, examples, feedback)
            best = keep_best(best, draft, patient)
            failed = reward(draft, patient)[1]
            show.step(f"{patient['name']} draft {turn}", f"{len(draft)} characters, {failed}")
            if not failed:
                break
            feedback = f"Your draft:\n{draft}\nIt failed: {'; '.join(failed)}.{advice(draft)}"
        if not reward(best, patient)[1]:
            examples = [*examples, best][-2:]
        sent.append(best)
    return sent


def advice(draft: str) -> str:
    """Turn a score into a next step. A model cannot count characters, but it can drop words."""
    extra = len(draft) - LONGEST
    if extra <= 0:
        return ""
    return f" Delete at least {extra // 4 + 3} words. Keep the name, date, phone and STOP."


def write(patient: dict, examples: list[str], feedback: str) -> str:
    shown = "".join(f"\n\nA reminder that scored full marks:\n{e}" for e in examples)
    return chat(
        f"{BRIEF}\n\nPatient: {patient['name']}. Visit: {patient['visit']}.{shown}\n\n{feedback}"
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


def keep_best(best: str, new: str, patient: dict) -> str:
    """The guard: a lower score never replaces a higher one."""
    if best and reward(best, patient)[0] >= reward(new, patient)[0]:
        return best
    return new


def measure(case: dict, sent: list[str]) -> int:
    return sum(reward(text, p)[0] for text, p in zip(sent, case["patients"], strict=True))


# PART 2: the brief and the patient lists

PHONE = "01632 960 515"

BRIEF = (
    f"Write a text message reminding a patient of an eye test at Harbour Opticians. Keep it "
    f"under {LONGEST} characters. Use the first name and the date as written. Give the booking "
    f"phone {PHONE}. Do not name any health condition. Stay calm, with no exclamation marks. "
    "End with how to stop texts, using the word STOP."
)


def _patient(name: str, date: str, visit: str) -> dict:
    return {"name": name, "date": date, "visit": f"{visit} Date: {date}."}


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
