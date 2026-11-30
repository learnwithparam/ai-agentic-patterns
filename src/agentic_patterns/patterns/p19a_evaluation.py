"""Score every prompt change on a labelled set before you ship it."""

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "reviews tagged right after the change"
BETTER = "higher"
GUARD = "ship_decision"
BROKEN = "return True"


class Tags(BaseModel):
    tags: list[list[str]]  # one list per review, in order


def naive(case: dict) -> dict:
    """Try the new prompt on the review that started the complaint. Ship if it looks right."""
    sample, wanted = case["example"]
    got = tag(case["new"], [sample])[0]
    show.step("one example", f"{sample} -> {sorted(got)}")
    prompt = case["new"] if sorted(got) == sorted(wanted) else case["old"]
    return live(prompt, case["new"])


def pattern(case: dict) -> dict:
    old_score = score(case["old"], GOLD)
    new_score = score(case["new"], GOLD)
    show.step("gold set, old prompt", f"{old_score} of {len(GOLD)}")
    show.step("gold set, new prompt", f"{new_score} of {len(GOLD)}")
    prompt = case["new"] if ship_decision(old_score, new_score) else case["old"]
    return live(prompt, case["new"])


def ship_decision(old_score: int, new_score: int) -> bool:
    """The guard: a change ships only when the gold set does not get worse."""
    return new_score >= old_score


def score(prompt: str, labelled: list[tuple]) -> int:
    """Code compares each answer with the label. No model grades."""
    got = tag(prompt, [review for review, _ in labelled])
    return sum(sorted(g) == sorted(w) for g, (_, w) in zip(got, labelled, strict=False))


def tag(prompt: str, reviews: list[str]) -> list[list[str]]:
    numbered = "\n".join(f"{number}. {text}" for number, text in enumerate(reviews, 1))
    return chat(f"{prompt}\n\n{numbered}", schema=Tags).data.tags


def live(prompt: str, new: str) -> dict:
    """What customers get: the chosen prompt on this week's new reviews."""
    shipped = "new" if prompt == new else "old"
    show.step("shipped", f"the {shipped} prompt")
    got = tag(prompt, [review for review, _ in LIVE])
    return {"shipped": shipped, "tags": got}


def measure(case: dict, made: dict) -> int:
    return sum(sorted(g) == sorted(w) for g, (_, w) in zip(made["tags"], LIVE, strict=False))


# PART 2: the tag rules, the labelled reviews and the proposed prompt changes

BASE = (
    "Tag each laundrette review. Use only these tags: machines, price, staff, cleanliness, "
    "payment. 'payment' covers the card reader, coins and the app. 'price' is only about how "
    "much it costs. A review can have several tags. Give one list of tags per review."
)

GOLD = [
    ("Dryer 3 ate my coins and never started.", ["machines", "payment"]),
    ("Lovely woman at the desk helped me fold.", ["staff"]),
    ("Floor was sticky and the lint bins were full.", ["cleanliness"]),
    ("Eight dollars for one wash is steep.", ["price"]),
    ("The app charged me twice.", ["payment"]),
    ("Washer leaked soapy water all over the floor.", ["machines", "cleanliness"]),
    ("Prices went up and the man in charge was rude about it.", ["price", "staff"]),
    ("Card reader down again, had to find a cash machine.", ["payment"]),
    ("Big machines took my duvet with no trouble.", ["machines"]),
    ("Clean, cheap and friendly.", ["cleanliness", "price", "staff"]),
]

LIVE = [
    ("Machine 5 stopped mid cycle and kept my money.", ["machines", "payment"]),
    ("Attendant was kind when I lost a sock.", ["staff"]),
    ("Smelled of mould near the washers.", ["cleanliness"]),
    ("Cheapest wash in town.", ["price"]),
    ("Tap to pay works at last.", ["payment"]),
    ("Dryers are hot and quick, and the place is spotless.", ["machines", "cleanliness"]),
    ("Paid six dollars for a dryer that blew cold air.", ["price", "machines"]),
    ("Staff would not refund the coins the washer swallowed.", ["staff", "payment", "machines"]),
]

CASES = [
    {
        "old": BASE,
        "new": BASE + " Pick only the single most important tag for each review, to keep "
        "reports tidy.",
        "example": ("Eight dollars for one wash is steep.", ["price"]),
    },
    {
        "old": BASE,
        "new": BASE + " Any mention of money, coins, cards or cost counts as price.",
        "example": ("The drink machine wants two dollars, too much.", ["price"]),
    },
    {
        "old": BASE,
        "new": BASE + " Tag only what the writer is unhappy about. Praise gets no tags.",
        "example": ("The washers never work properly.", ["machines"]),
    },
]
