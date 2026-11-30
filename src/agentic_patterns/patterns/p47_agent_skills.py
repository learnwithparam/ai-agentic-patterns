"""Keep a short menu in the prompt and load one skill only when it is needed."""

from pydantic import BaseModel

from agentic_patterns import llm, show
from agentic_patterns.llm import chat

MEASURE = "tokens used (a letter that breaks its rules adds 10000)"
BETTER = "lower"
GUARD = "missing_lines"
BROKEN = "return []"
PENALTY = 10000


class Pick(BaseModel):
    skill: str


def naive(case: dict) -> dict:
    """Put every letter rule in the prompt, every time."""
    start = used_tokens()
    rules = "\n\n".join(f"## {name}\n{skill['body']}" for name, skill in SKILLS.items())
    letter = write(rules, case["request"])
    return {"letter": letter, "tokens": used_tokens() - start}


def pattern(case: dict) -> dict:
    start = used_tokens()
    name = pick(case["request"])
    show.step("skill loaded", name)
    skill = SKILLS[name]
    letter = write(skill["body"], case["request"])
    missing = missing_lines(letter, skill)
    if missing:
        show.step("check failed, writing again", missing)
        letter = write(skill["body"], f"{case['request']}\nYou left out: {missing}")
        if missing_lines(letter, skill):
            raise RuntimeError("the letter still breaks its rules, so nothing is sent")
    return {"letter": letter, "tokens": used_tokens() - start}


def pick(request: str) -> str:
    """The model sees only the name and one line for each skill."""
    menu = "\n".join(f"- {name}: {skill['about']}" for name, skill in SKILLS.items())
    chosen = chat(
        f"Skills:\n{menu}\n\nRequest: {request}\nWhich one skill name fits?", schema=Pick
    ).data.skill
    if chosen not in SKILLS:
        raise ValueError(f"no skill is called {chosen!r}")
    return chosen


def write(rules: str, request: str) -> str:
    return chat(
        f"Letter rules:\n{rules}\n\nWrite the letter for this request, following the "
        f"matching rules: {request}",
    ).text


def missing_lines(letter: str, skill: dict) -> list[str]:
    """The guard: each line the clinic requires must appear word for word."""
    plain = " ".join(letter.split()).lower()
    return [line for line in skill["must"] if line.lower() not in plain]


def used_tokens() -> int:
    return llm.METER.input_tokens + llm.METER.output_tokens


def measure(case: dict, made: dict) -> int:
    broken = missing_lines(made["letter"], SKILLS[case["skill"]])
    return made["tokens"] + (PENALTY if broken else 0)


# PART 2: the clinic's letter skills and three requests


def skill(about: str, guide: str, *must: str) -> dict:
    quoted = " ".join(f'Include this exact sentence: "{line}"' for line in must)
    return {"about": about, "body": f"{guide} {HOUSE} {quoted}", "must": list(must)}


HOUSE = (
    "Open with the patient's first name. Use short paragraphs and plain words. Never mention "
    "other patients. Never give a diagnosis in a letter. Give dates in words, with the day "
    "of the week. Put the amount in pounds when money is named. Do not promise a result. "
    "Offer a phone call to anyone who may be worried. Sign off with 'Warm regards' and "
    "'The team at Elm Street Dental'. Keep the letter under one hundred and fifty words."
)

SKILLS = {
    "recall": skill("Invite a patient back for a routine check.",
                    "Say how long since the last visit and why a check matters.",
                    "You can book by phone or at the front desk."),
    "missed-visit": skill("A patient did not come to a booked visit.",
                          "Be kind, assume a good reason, and offer a new time.",
                          "Please give us one day's notice if you cannot attend."),
    "treatment-plan": skill("Explain the cost and steps of planned treatment.",
                            "List the steps in order and the price of each.",
                            "This estimate is valid for three months.",
                            "You may ask any question before you agree."),
    "after-extraction": skill("Care advice after a tooth is taken out.",
                              "Explain rest, food, rinsing and pain relief.",
                              "Call us at once if bleeding does not stop."),
    "overdue-bill": skill("Remind a patient of an unpaid bill.",
                          "State the amount and the visit date. Stay polite.",
                          "We are happy to agree a payment plan.",
                          "If you have already paid, thank you."),
    "referral": skill("Tell a patient they are referred to a specialist.",
                      "Name the kind of specialist and what happens next.",
                      "The specialist's office will contact you with a date."),
    "child-first-visit": skill("Welcome a child before their first visit.",
                               "Explain what happens in friendly words for the parent.",
                               "A parent or guardian must come with the child."),
    "price-change": skill("Tell patients that prices are changing.",
                          "Give the date the new prices start and where to see them.",
                          "Booked treatment keeps the price you were quoted."),
}

CASES = [
    {"skill": "missed-visit",
     "request": "Ravi did not turn up for his filling on Tuesday. Write to him."},
    {"skill": "overdue-bill",
     "request": "Joan still owes 85 pounds from her visit on the first Monday of May."},
    {"skill": "after-extraction",
     "request": "Marek had a back tooth taken out this morning. Send him the care letter."},
]
