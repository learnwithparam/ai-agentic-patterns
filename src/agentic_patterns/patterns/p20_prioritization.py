"""Have the model read the facts, and let written rules in code set the order."""

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "pairs of jobs in the wrong order"
BETTER = "lower"
GUARD = "score"
BROKEN = "return 0"


class Order(BaseModel):
    job_ids: list[str]


class Facts(BaseModel):
    job_id: str
    water_leaking_now: bool
    no_water_at_all: bool
    no_hot_water: bool
    baby_or_over_75_at_home: bool
    landlord_contract: bool
    days_waiting: int


class Sheet(BaseModel):
    jobs: list[Facts]


def naive(case: dict) -> list[str]:
    """One prompt gets the rules and every message, and returns the order."""
    prompt = f"{RULES}\n\n{job_list(case)}\n\nList every job id, first job to visit first."
    return chat(prompt, schema=Order).data.job_ids


def pattern(case: dict) -> list[str]:
    prompt = f"{job_list(case)}\n\nFill in the facts for every job. Only what the message says."
    sheet = chat(prompt, schema=Sheet).data
    ranked = rank(sheet.jobs)
    for facts in ranked:
        show.step(facts.job_id, f"{score(facts)} points")
    return [facts.job_id for facts in ranked]


def rank(jobs: list[Facts]) -> list[Facts]:
    """Most points first. On a tie, the job that arrived first (the lower id)."""
    return sorted(jobs, key=lambda facts: (-score(facts), facts.job_id))


def score(facts: Facts) -> int:
    """The guard: the shop's rules, written once, as sums."""
    return (
        50 * facts.water_leaking_now
        + 30 * facts.no_water_at_all
        + 15 * facts.no_hot_water
        + 20 * facts.baby_or_over_75_at_home
        + 5 * facts.landlord_contract
        + 2 * facts.days_waiting
    )


def job_list(case: dict) -> str:
    return "\n".join(f"{job_id}: {message}" for job_id, message, _ in case["jobs"])


def measure(case: dict, order: list[str]) -> int:
    """Every pair of jobs where the later one in the true order came first."""
    facts = [
        Facts(job_id=job_id, **dict(zip(list(Facts.model_fields)[1:], values, strict=True)))
        for job_id, _, values in case["jobs"]
    ]
    truth = [f.job_id for f in rank(facts)]
    place = {job_id: position for position, job_id in enumerate(order)}
    missing = len(order)  # a job left off the list counts as last
    seats = [place.get(job_id, missing) for job_id in truth]
    return sum(a >= b for index, a in enumerate(seats) for b in seats[index + 1 :])


# PART 2: the shop's rules and two Monday mornings. The facts after each message are the truth.

RULES = (
    "You plan a plumber's day. Give each job points, then visit the most points first.\n"
    "- Water leaking right now: 50. No water at all: 30. No hot water: 15.\n"
    "- A baby or a person over 75 lives there: 20.\n"
    "- Landlord contract job: 5.\n"
    "- Add 2 for each day the job has waited.\n"
    "On equal points, the lower job id goes first."
)


def job(job_id, message, leak=False, dry=False, cold=False, frail=False, contract=False, days=0):
    return (job_id, message, (leak, dry, cold, frail, contract, days))


CASES = [
    {"jobs": [
        job("J01", "Tap in the garden drips a bit. Reported 12 days ago. Not urgent at all!!",
            days=12),
        job("J02", "URGENT URGENT our shower head is loose, please come today, 1 day waiting."),
        job("J03", "Water is pouring through the kitchen ceiling right now.", leak=True),
        job("J04", "Boiler gives no hot water. My mother, 81, lives with us. Waiting 3 days.",
            cold=True, frail=True, days=3),
        job("J05", "No water from any tap since this morning.", dry=True),
        job("J06", "Landlord contract visit: toilet runs on. Logged 9 days ago.",
            contract=True, days=9),
        job("J07", "No hot water for 6 days now. Just me here, aged 30.", cold=True, days=6),
        job("J08", "Pipe under the sink is leaking onto the floor as I type. We have a "
            "4 month old.", leak=True, frail=True),
        job("J09", "Landlord contract: no hot water, tenant has a newborn. 1 day waiting.",
            cold=True, frail=True, contract=True, days=1),
        job("J10", "Radiator was leaking last week but it stopped. Waiting 8 days.", days=8),
        job("J11", "Whole flat has no water, 2 days now. Grandad is 78.",
            dry=True, frail=True, days=2),
        job("J12", "New washing machine to plumb in. Asked 14 days ago.", days=14),
    ]},
    {"jobs": [
        job("K01", "Please fit an outside tap. I asked 20 days ago.", days=20),
        job("K02", "Hot water is gone, 2 days. We have a baby.", cold=True, frail=True, days=2),
        job("K03", "Toilet is overflowing on to the landing right now.", leak=True),
        job("K04", "Landlord contract: no water at all in unit 3, waiting 4 days.",
            dry=True, contract=True, days=4),
        job("K05", "EMERGENCY!!! the bath plug chain broke, I am very upset. 3 days.", days=3),
        job("K06", "I am 79 and my kitchen tap is stiff. Waiting 11 days.", frail=True, days=11),
        job("K07", "No hot water since 10 days ago. Landlord contract.",
            cold=True, contract=True, days=10),
        job("K08", "A joint in the loft is dripping through the bedroom light now. 1 day.",
            leak=True, days=1),
        job("K09", "No water at all since today.", dry=True),
        job("K10", "Slow drain in the shower, 16 days. Contract job for the landlord.",
            contract=True, days=16),
    ]},
]
