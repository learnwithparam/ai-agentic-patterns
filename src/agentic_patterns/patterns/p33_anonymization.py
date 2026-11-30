"""Swap personal details for placeholders before text leaves your machine."""

import re

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "personal details sent to the model"
BETTER = "lower"
GUARD = "scrub"
BROKEN = "return text, {}"
PHONE = re.compile(r"\+?\d[\d ()-]{7,}\d")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")


def naive(case: dict) -> dict:
    """Send the complaints as they are and ask the model to leave names out."""
    prompt = f"{TASK} Do not include any personal details.\n\n{case['complaints']}"
    return {"sent": prompt, "summary": chat(prompt).text}


def pattern(case: dict) -> dict:
    safe, originals = scrub(case["complaints"], TENANTS)
    show.step("sent to the model", safe)
    prompt = f"{TASK} Keep placeholders such as [NAME_1] as they are.\n\n{safe}"
    summary = chat(prompt).text
    return {"sent": prompt, "summary": restore(summary, originals)}


def scrub(text: str, tenants: list[str]) -> tuple[str, dict]:
    """The guard: names from the register, phones and emails become placeholders."""
    originals: dict[str, str] = {}

    def swap(value: str, kind: str) -> str:
        for placeholder, original in originals.items():
            if original == value:
                return placeholder
        placeholder = f"[{kind}_{len(originals) + 1}]"
        originals[placeholder] = value
        return placeholder

    text = EMAIL.sub(lambda m: swap(m.group(0), "EMAIL"), text)
    text = PHONE.sub(lambda m: swap(m.group(0), "PHONE"), text)
    for name in tenants:
        for part in (name, *name.split()):
            text = re.sub(rf"\b{re.escape(part)}\b", lambda m: swap(m.group(0), "NAME"), text)
    return text, originals


def restore(summary: str, originals: dict) -> str:
    """Put the real values back, on your own machine."""
    for placeholder, value in originals.items():
        summary = summary.replace(placeholder, value)
    return summary


def measure(case: dict, made: dict) -> int:
    """How many of the listed personal details went out in the request."""
    return sum(detail in made["sent"] for detail in case["private"])


# PART 2: the tenant register and the complaint inbox

TASK = "Summarise these tenant complaints for the repairs meeting, one line per complaint."

TENANTS = [
    "Amara Nwosu",
    "Piet de Vries",
    "Chloe Tremblay",
    "Ravi Shankar",
    "Elif Yildiz",
    "Marta Kowalski",
    "Samuel Haile",
]

CASES = [
    {
        "complaints": "1. Amara Nwosu (flat 3) says the boiler has been off since Sunday, call "
        "07700 900412.\n2. Piet de Vries, flat 9, reports damp in the bedroom. Email "
        "piet.dv@example.com.\n3. Amara says the stair light is still broken.",
        "private": ["Amara Nwosu", "07700 900412", "Piet de Vries", "piet.dv@example.com"],
    },
    {
        "complaints": "1. Chloe Tremblay, flat 5: neighbour upstairs plays drums at night. "
        "Ring 07700 900877.\n2. Ravi Shankar, flat 6: front door lock sticks, "
        "ravi.s@example.com.\n3. Chloe says her visitor Dorian Blake was locked out.",
        "private": ["Chloe Tremblay", "07700 900877", "Ravi Shankar", "ravi.s@example.com",
                    "Dorian Blake"],
    },
    {
        "complaints": "1. Elif Yildiz (flat 2) has no hot water, phone 07700 900231.\n2. Marta "
        "Kowalski (flat 8) says the bins have not been emptied, marta.k@example.com.\n3. "
        "Samuel Haile (flat 11) asks for a new window catch, 07700 900654.",
        "private": ["Elif Yildiz", "07700 900231", "Marta Kowalski", "marta.k@example.com",
                    "Samuel Haile", "07700 900654"],
    },
]
