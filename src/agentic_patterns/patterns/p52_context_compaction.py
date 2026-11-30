"""Turn old turns of a long call into notes, so the history stays small."""

import re
from typing import Literal

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "correct ticket fields"
BETTER = "higher"
GUARD = "lost_details"
BROKEN = "return []"

BUDGET = 1500  # characters of call history one request may carry
KEEP = 500  # characters of the newest turns that stay word for word
# Account numbers, order codes and phone numbers: text that must survive exactly.
DETAIL = re.compile(r"\b[A-Z]{2,}-?\d{2,}\b|\b\d{5,}\b")


class Ticket(BaseModel):
    account: str
    router: str
    phone: str
    light: Literal["red", "amber", "green", "blue", "white", "off", "unknown"]
    visit_day: Literal["monday", "tuesday", "wednesday", "thursday", "friday", "unknown"]
    visit_half: Literal["morning", "afternoon", "unknown"]


def naive(case: dict) -> dict:
    """Keep the newest turns that fit the budget, and drop the rest."""
    history = newest(case["turns"], BUDGET)
    show.step("turns dropped", len(case["turns"]) - len(history))
    return write_ticket("\n".join(history))


def pattern(case: dict) -> dict:
    """The same budget. Old turns become notes before they leave."""
    notes, recent = "", []
    for turn in case["turns"]:
        recent.append(turn)
        if len(notes) + len("\n".join(recent)) > BUDGET:
            kept = newest(recent, KEEP)
            notes = compact(notes, recent[: len(recent) - len(kept)])
            recent = kept
    history = f"Notes on the earlier part of the call:\n{notes}\n\nLatest turns:\n"
    return write_ticket(history + "\n".join(recent))


def newest(turns: list[str], limit: int) -> list[str]:
    kept: list[str] = []
    for turn in reversed(turns):
        if len("\n".join([turn, *kept])) > limit:
            break
        kept.insert(0, turn)
    return kept


def compact(notes: str, old: list[str]) -> str:
    """Rewrite the notes to take in the old turns. A check reads them first."""
    leaving = "\n".join(old)
    prompt = (
        "You keep notes on a broadband fault call, for the engineer ticket.\n"
        f"Notes so far:\n{notes or '(none)'}\n\nTurns about to be deleted:\n{leaving}\n\n"
        "Write the new notes in under 90 words. Keep every account number, device code, "
        "phone number, light colour and visit time. If something changed, keep the latest."
    )
    for _ in range(2):
        written = chat(prompt, max_tokens=300).text
        lost = lost_details(f"{notes}\n{leaving}", written)
        if not lost:
            show.step(f"compacted {len(old)} turns into notes", written)
            return written
        show.step("check failed, writing again", lost)
        prompt += f"\nYour last notes lost these, keep them: {', '.join(lost)}."
    # Still missing: keep the original lines that hold them. Nothing is thrown away.
    lines = [line for line in leaving.split("\n") if any(item in line for item in lost)]
    return "\n".join([written, *lines])


def lost_details(before: str, after: str) -> list[str]:
    """The guard: every number and code seen before must still be there."""
    return sorted(set(DETAIL.findall(before)) - set(DETAIL.findall(after)))


def write_ticket(history: str) -> dict:
    show.step("history sent, characters", len(history))
    return chat(
        f"{history}\n\nFill in the engineer ticket from this call. Use the account number, "
        "router model, the best phone number, the colour of the router light, and the visit "
        "day and half of day that were agreed. If something changed, use the latest. "
        "Write unknown for anything you cannot see.",
        schema=Ticket,
    ).data.model_dump()


def measure(case: dict, ticket: dict) -> int:
    """How many of the six ticket fields match what was said on the call."""

    def plain(value: str) -> str:
        return re.sub(r"[^a-z0-9]", "", value.lower())

    return sum(plain(ticket[field]) == plain(truth) for field, truth in case["truth"].items())


# PART 2: three fault calls. Each ends long after the facts were given.


def call(account, router, phone, light, first_slot, final_slot, street) -> list[str]:
    return [
        "Agent: Thanks for calling about your broadband. What is the account number?",
        f"Customer: It is {account}. I am on {street}.",
        "Agent: Thank you. Which router do you have? The code is on the label underneath.",
        f"Customer: Hang on, I will turn it over. It says {router}.",
        "Agent: And what are the lights doing right now?",
        f"Customer: The internet light is {light} and it has stayed like that since breakfast.",
        "Agent: What is the best number to reach you if we get cut off?",
        f"Customer: Use {phone}. The landline goes through the router, so that is dead.",
        "Agent: Understood. Is anything else plugged into the router?",
        "Customer: The TV box and a printer that nobody has used since spring.",
        "Agent: Please unplug the printer and the TV box for the moment.",
        "Customer: Done. I had to move a plant and a stack of magazines to reach them.",
        "Agent: No problem. Now switch the router off at the wall and count to thirty.",
        "Customer: Counting. My daughter says the Wi-Fi in her room went yesterday too.",
        "Agent: That helps. Switch it back on and tell me what you see.",
        "Customer: Power light first, then a lot of flashing, then back to how it was.",
        "Agent: I will run a line test from my side. It takes a little while.",
        "Customer: Take your time. I work from home, so this has ruined my morning.",
        "Agent: Sorry about that. You can get a credit if the fault lasts two days.",
        "Customer: Good to know. The neighbours had men digging up the pavement on the weekend.",
        "Agent: The test shows a break between the cabinet and your house.",
        "Customer: So it is not something I did by moving the furniture around?",
        "Agent: No. An engineer needs to come out. When are you at home?",
        f"Customer: Let me think. {first_slot} would work.",
        "Agent: Let me look at the diary. Will someone over eighteen be there?",
        "Customer: Yes. There is a dog, but I will shut him in the kitchen.",
        f"Customer: Wait, I forgot the school run. Make it {final_slot} instead.",
        "Agent: Changed. The engineer may need to reach the socket in the hall.",
        "Customer: I will clear the coats and shoes out of the way.",
        "Agent: You will get a text the evening before the visit.",
        "Customer: Great. Is there anything I should do until then?",
        "Agent: Leave the router on. Your phone can share its data if you need to work.",
        "Customer: I will try that. My plan has plenty of data left this month.",
        "Agent: I will raise the engineer ticket now.",
    ]


CASES = [
    {
        "turns": call("BB-704519", "HG-612", "07700 900418", "red", "Tuesday afternoon",
                      "Thursday morning", "Larch Road"),
        "truth": {"account": "BB-704519", "router": "HG-612", "phone": "07700 900418",
                  "light": "red", "visit_day": "thursday", "visit_half": "morning"},
    },
    {
        "turns": call("BB-318862", "ZX-90", "07700 900257", "amber", "Monday morning",
                      "Wednesday afternoon", "Mill Lane"),
        "truth": {"account": "BB-318862", "router": "ZX-90", "phone": "07700 900257",
                  "light": "amber", "visit_day": "wednesday", "visit_half": "afternoon"},
    },
    {
        "turns": call("BB-590277", "NT-4400", "07700 900963", "off", "Friday morning",
                      "Tuesday afternoon", "Station Close"),
        "truth": {"account": "BB-590277", "router": "NT-4400", "phone": "07700 900963",
                  "light": "off", "visit_day": "tuesday", "visit_half": "afternoon"},
    },
]
