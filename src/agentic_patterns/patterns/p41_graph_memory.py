"""Store who links to whom, then follow the links in code."""

import re
from typing import Literal

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "right approvers"
BETTER = "higher"
NO_WIN = "both versions named every approver, so the page says it did not win"
REPEATS = 3  # the gap is small, so every case runs three times
GUARD = "keep_links"
BROKEN = "return links"
Relation = Literal["paid from", "held by", "limit", "reports to", "away", "covered by"]
RULES = (
    "A spend is approved by the holder of the fund that pays for it. If the amount is over "
    "that person's limit, it goes up to the person they report to, again and again, until "
    "someone's limit is high enough. If the person found that way is away, the person "
    "covering for them approves instead."
)


class Link(BaseModel):
    start: str
    relation: Relation
    end: str


class Links(BaseModel):
    links: list[Link]


def naive(case: dict) -> list[str]:
    """Paste every note and the rules, and ask."""
    return [
        last_name(chat(
            "Notes:\n" + "\n".join(NOTES) + f"\n\n{RULES}\n\nWho approves {amount} pounds "
            f"for the {project} project? Work it out, then end with a line like APPROVER: Name",
            max_tokens=4000,
        ).text)
        for project, amount, _ in case["spends"]
    ]


def last_name(text: str) -> str:
    found = re.findall(r"APPROVER\W*?([A-Z][a-z]+)", text)
    return found[-1] if found else "unknown"


def pattern(case: dict) -> list[str]:
    graph = build_graph(NOTES)
    show.step("links stored", len(graph))
    return [approver(graph, project, amount) for project, amount, _ in case["spends"]]


def build_graph(notes: list[str]) -> dict[tuple[str, str], str]:
    """The model reads the notes once. Code keeps what it can find in them."""
    reply = chat(
        "\n".join(notes) + "\n\nList every link in these notes. Use names exactly as written, "
        "without the words 'project' or 'the'. Shapes: project 'paid from' fund. fund "
        "'held by' person. person 'limit' number. person 'reports to' person. person 'away' "
        "'yes'. person who is away 'covered by' person who covers.",
        schema=Links,
        max_tokens=4000,
    )
    links = keep_links(reply.data.links, " ".join(notes))
    return {(link.start.lower(), link.relation): link.end for link in links}


def keep_links(links: list[Link], source: str) -> list[Link]:
    """The guard: drop any link that names something the notes never say."""
    text = source.lower().replace(",", "")
    return [
        link for link in links
        if link.start.lower() in text
        and (link.relation == "away" or link.end.lower().replace(",", "") in text)
    ]


def approver(graph: dict, project: str, amount: int) -> str:
    """Walk the links. No model is needed here."""
    fund = graph.get((project.lower(), "paid from"))
    person = graph.get((str(fund).lower(), "held by"))
    seen = set()
    while person and person not in seen:
        seen.add(person)
        limit = graph.get((person.lower(), "limit"), "0")
        if int("".join(c for c in limit if c.isdigit()) or 0) >= amount:
            break
        person = graph.get((person.lower(), "reports to"))
    if not person:
        return "unknown"
    if (person.lower(), "away") in graph:
        return graph.get((person.lower(), "covered by"), "unknown")
    return person


def measure(case: dict, names: list[str]) -> int:
    return sum(
        got.strip(" .").lower() == want.lower()
        for got, (_, _, want) in zip(names, case["spends"], strict=True)
    )


# PART 2: notes from a small charity and the spends that need a signature

NOTES = [
    "The Food Bank project is paid from the Relief Fund.",
    "Omar holds the Youth Fund.",
    "Lena may sign up to 500 pounds.",
    "The Summer Camp project is paid from the Youth Fund.",
    "Priya reports to Dan.",
    "Dan may sign up to 5,000 pounds.",
    "The Relief Fund is held by Priya.",
    "Omar may sign up to 300 pounds.",
    "Ruth may sign up to 20,000 pounds.",
    "The Roof Repair project is paid from the Building Fund.",
    "Sam is away this month.",
    "Omar reports to Lena.",
    "The Building Fund is held by Sam.",
    "Priya may sign up to 800 pounds.",
    "Lena reports to Dan.",
    "Sam may sign up to 2,000 pounds.",
    "Dan is away this month.",
    "While Dan is away, Mei covers for him.",
    "Sam reports to Ruth.",
    "While Sam is away, Joel covers for him.",
    "Mei reports to Ruth.",
    "Joel reports to Sam.",
    "Joel may sign up to 1,000 pounds.",
    "Dan reports to Ruth.",
    "The Choir project is paid from the Arts Fund.",
    "The Arts Fund is held by Nadia.",
    "Nadia reports to Lena.",
    "Nadia may sign up to 150 pounds.",
    "Mei may sign up to 4,000 pounds.",
    "The Garden project is paid from the Green Fund.",
    "The Green Fund is held by Tess.",
    "Tess reports to Priya.",
    "Tess may sign up to 100 pounds.",
]

CASES = [
    {"spends": [("Summer Camp", 900, "Mei"), ("Roof Repair", 1500, "Joel")]},
    {"spends": [("Garden", 700, "Priya"), ("Choir", 450, "Lena")]},
    {"spends": [("Roof Repair", 6000, "Ruth"), ("Garden", 2500, "Mei")]},
]
