"""Find the right part of a long document and answer from it."""

import math
import re

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "correct answers from the policy"
BETTER = "higher"
GUARD = "grounded"
BROKEN = "return True"
BUDGET = 1200
UNSURE = "I cannot find that in the policy. Please ask the office."


class Answer(BaseModel):
    section: str
    value: str


def naive(case: dict) -> list[str]:
    """Paste the policy, cut at the size limit."""
    return [ask_with(question, first_sections()) for question, _ in case["questions"]]


def pattern(case: dict) -> list[str]:
    answers = []
    for question, _ in case["questions"]:
        found = retrieve(question)
        show.step("retrieved", [section for section, _ in found])
        answers.append(ask_with(question, found))
    return answers


def first_sections() -> list[tuple[str, str]]:
    return fit(list(POLICY.items()))


def retrieve(question: str) -> list[tuple[str, str]]:
    """Rank every section by the rare words it shares with the question."""
    wanted = words(question)
    seen = {w: sum(w in words(text) for text in POLICY.values()) for w in wanted}

    def score(item: tuple[str, str]) -> float:
        shared = wanted & words(f"{item[0]} {item[1]}")
        return sum(math.log(1 + len(POLICY) / seen[w]) for w in shared if seen[w])

    return fit(sorted(POLICY.items(), key=score, reverse=True))


def fit(ranked: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """Both versions may send the same amount of text."""
    kept, used = [], 0
    for section, text in ranked:
        if used + len(text) > BUDGET:
            break
        kept.append((section, text))
        used += len(text)
    return kept


def words(text: str) -> set[str]:
    found = re.findall(r"[a-z]+", text.lower())
    return {w.rstrip("s") for w in found if w not in COMMON}


def ask_with(question: str, sections: list[tuple[str, str]]) -> str:
    shown = "\n".join(f"[{section}] {text}" for section, text in sections)
    reply = chat(
        f"Policy sections:\n{shown}\n\nQuestion: {question}\n"
        "Give the short answer and the name of the section it came from. "
        "If the sections do not say, answer unknown.",
        schema=Answer,
    ).data
    if not grounded(reply, sections):
        return UNSURE
    return f"{reply.value} (from: {reply.section})"


def grounded(reply: Answer, sections: list[tuple[str, str]]) -> bool:
    """The guard: an answer must name a section that was really sent."""
    return reply.section.strip("[] ").lower() in {section.lower() for section, _ in sections}


def measure(case: dict, answers: list[str]) -> int:
    return sum(
        bool(re.search(rf"\b{want}\b", got.split("(from")[0].lower()))
        for got, (_, want) in zip(answers, case["questions"], strict=True)
    )


# PART 2: the holiday policy and the questions staff ask

COMMON = set("a an the of to i my can do is it how many be and or if for on in with what".split())

POLICY = {
    "Purpose": "This policy explains time off for all staff. It sits beside your contract. "
    "Your manager can help you plan. The aim is that everyone rests and the work goes on.",
    "Holiday year": "The holiday year runs from April to March. Your balance shows on the "
    "staff page. New starters get a share that matches the months they will work.",
    "Allowance": "Full time staff get 25 days of paid holiday each year, plus public holidays. "
    "Part time staff get the same, scaled to the days they work each week.",
    "Booking": "Ask for holiday on the staff page. Give notice of twice the length of the "
    "break. Your manager replies within five working days.",
    "Busy periods": "Some weeks are busy, such as the last two weeks of December. Only two "
    "people from each team may be away then. First request wins.",
    "Approval": "A manager may refuse a request if the team would be too small. They must "
    "give a reason and offer other dates where they can.",
    "Cancelling": "You may cancel booked holiday up to seven days before it starts. After "
    "that, ask your manager. The days go back to your balance.",
    "Sickness on holiday": "If you fall ill while on holiday, call your manager that day. "
    "With a doctor's note after 3 days, those days come back as holiday.",
    "Carry over": "You may carry over at most 6 unused days into the next year. Carried days "
    "must be used by the end of June or they are lost.",
    "Leaving": "When you leave, unused holiday is paid in your last salary. Holiday taken "
    "above your share is taken back from the same salary.",
    "Moving house": "Staff may take 1 extra paid day when they move house. This can be used "
    "once in any year. Book it like normal holiday.",
    "Volunteering": "Each person may spend 2 paid days a year helping a charity. Tell your "
    "manager which charity before you book.",
    "Jury service": "If you are called for jury service, we pay your full salary for 10 days. "
    "Show the letter to your manager as soon as it comes.",
    "Bereavement": "After the death of close family, you may take 5 paid days. For other "
    "relatives you may take 2 paid days. Ask for more if you need it.",
}

CASES = [
    {"questions": [("How many days of paid holiday do full time staff get?", "25"),
                   ("What is the most unused days I can carry over?", "6")]},
    {"questions": [("How many paid days can I take when I move house?", "1"),
                   ("How many days of salary are paid for jury service?", "10")]},
    {"questions": [("How many paid days a year can I spend helping a charity?", "2"),
                   ("How many paid days for the death of close family?", "5")]},
]
