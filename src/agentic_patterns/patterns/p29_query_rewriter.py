"""Turn a chatty request into a clear search before searching."""

import re

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "right book listed first"
BETTER = "higher"
GUARD = "usable"
BROKEN = "return rewritten"


class Search(BaseModel):
    words: str


def naive(case: dict) -> str:
    """Search with everything the reader typed."""
    return search(" ".join(case["chat"]))


def pattern(case: dict) -> str:
    rewritten = rewrite(case["chat"])
    show.step("search words", rewritten)
    return search(usable(rewritten, case["chat"]))


def rewrite(messages: list[str]) -> str:
    chat_text = "\n".join(f"Reader: {m}" for m in messages)
    reply = chat(
        f"{chat_text}\n\nWrite the search words for the one book the reader wants now. "
        "Include only author, subject and title words they still want. Replace words like "
        "'her' or 'that one' with what they mean. Leave out anything they reject.",
        schema=Search,
    )
    return reply.data.words


def usable(rewritten: str, messages: list[str]) -> str:
    """The guard: never search with nothing. Fall back to the reader's own words."""
    return rewritten if words(rewritten) else " ".join(messages)


def search(query: str) -> str:
    """The catalogue only matches words. The most shared words wins."""
    wanted = words(query)
    return max(CATALOGUE, key=lambda title: len(wanted & words(f"{title} {CATALOGUE[title]}")))


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z]+", text.lower())) - FILLER


def measure(case: dict, title: str) -> int:
    return int(title == case["wanted"])


# PART 2: the library catalogue (title: author and subjects) and the chats

FILLER = set(
    "a an the of to i you do have any by is it that this one not no and or me my for on about "
    "but in with her his she he other book books please can was".split()
)

CATALOGUE = {
    "Salt Kitchen": "Mara Okafor cooking recipes preserving",
    "Salt Roads": "Mara Okafor history sea trade voyages",
    "The Quiet Orchard": "Mara Okafor novel family farm",
    "Garden Soil": "Peter Lind gardening soil compost",
    "Garden Birds": "Peter Lind birds wildlife garden",
    "Stars for Children": "Ines Ruiz astronomy children stars",
    "Night Sky Notes": "Ines Ruiz astronomy adult beginners",
    "Bread at Home": "Tom Hale cooking bread baking",
    "Cakes at Home": "Tom Hale cooking cakes baking",
    "Desert Voyages": "Ada Moss desert travel exploration",
    "Mountain Weather": "Ada Moss weather mountains walking",
    "Winter Voyages": "Ada Moss sea voyages polar ice cold exploration",
}

CASES = [
    {
        "chat": [
            "Do you have Salt Kitchen, the cooking one by Mara Okafor?",
            "Actually I don't need recipes any more.",
            "Did she write a history one too?",
        ],
        "wanted": "Salt Roads",
    },
    {
        "chat": [
            "I loved Stars for Children by Ines Ruiz.",
            "My son has read it. Now it is for me, an adult starting out.",
            "Anything else by her for that?",
        ],
        "wanted": "Night Sky Notes",
    },
    {
        "chat": [
            "I want something on voyages by Ada Moss, I already read the desert travel one.",
            "No, not the desert and not mountain walking.",
            "The cold one at sea, please.",
        ],
        "wanted": "Winter Voyages",
    },
]
