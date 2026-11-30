"""After every step, read the real records and check that the step took effect."""

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "parts of the move that really happened"
BETTER = "higher"
GUARD = "verified"
BROKEN = "return True"
TRIES = 3


class Step(BaseModel):
    action: str


class Plan(BaseModel):
    steps: list[Step]


class Gym:
    """The booking system. Some actions answer 'ok' the first time and change nothing."""

    def __init__(self, silent: tuple[str, ...]):
        self.silent = list(silent)
        self.facts: set[str] = set()

    def do(self, action: str) -> str:
        if action in self.silent:
            self.silent.remove(action)
        elif action in EFFECTS:
            self.facts.add(EFFECTS[action])
        return "ok"

    def read(self) -> set[str]:
        return set(self.facts)


def naive(case: dict) -> list[str]:
    """Plan, then run each step and believe the 'ok'."""
    gym = Gym(case["silent"])
    for step in plan(case):
        gym.do(step.action)
    return sorted(gym.read())


def pattern(case: dict) -> list[str]:
    gym = Gym(case["silent"])
    for step in plan(case):
        if not do_and_check(gym, step.action):
            show.step("stopped, a person must look", step.action)
            break
    return sorted(gym.read())


def do_and_check(gym: Gym, action: str) -> bool:
    """Execute, then verify. Try again a few times before giving up."""
    for attempt in range(1, TRIES + 1):
        gym.do(action)
        if verified(gym, action):
            show.step("done and checked", action)
            return True
        show.step(f"try {attempt} said ok, but nothing changed", action)
    return False


def plan(case: dict) -> list[Step]:
    menu = "\n".join(f"{name}: {about}" for name, about in ACTIONS.items())
    return chat(
        f"{case['request']}\n\nList the steps in order, using only these actions:\n{menu}",
        schema=Plan,
    ).data.steps


def verified(gym: Gym, action: str) -> bool:
    """The guard: trust what the records say now, not what the action answered."""
    return EFFECTS.get(action) in gym.read()


def measure(case: dict, facts: list[str]) -> int:
    """Count the wanted facts that are true in the system at the end."""
    return len(set(case["wanted"]) & set(facts))


# PART 2: the actions, what each should change, and the members

ACTIONS = {
    "open_membership": "start the membership at the new branch",
    "move_credits": "move unused class credits to the new branch",
    "move_bookings": "move booked personal training sessions",
    "move_direct_debit": "point the monthly payment at the new branch",
    "close_old_membership": "end the membership at the old branch",
    "send_new_card": "post an entry card for the new branch",
    "move_locker": "give a locker at the new branch",
}
EFFECTS = {
    "open_membership": "member at new branch",
    "move_credits": "credits at new branch",
    "move_bookings": "bookings at new branch",
    "move_direct_debit": "payments go to new branch",
    "close_old_membership": "old membership closed",
    "send_new_card": "new card sent",
    "move_locker": "locker at new branch",
}


def member(request: str, wanted: list[str], silent: tuple) -> dict:
    return {"request": request, "wanted": [EFFECTS[a] for a in wanted], "silent": silent}


MOVE = ["open_membership", "move_credits", "move_bookings", "move_direct_debit",
        "close_old_membership", "send_new_card"]

CASES = [
    member("Jo Park moves to the Harbour branch. Move the membership, credits, sessions and "
           "payment, close the old one and send a card. She has no locker.",
           MOVE, ("move_direct_debit",)),
    member("Sunil Rao moves to the North branch with everything: membership, credits, sessions, "
           "payment, a locker and a new card. Close the old membership.",
           [*MOVE, "move_locker"], ("move_credits", "send_new_card")),
    member("Ann Cole moves to the Station branch. Same as usual: membership, credits, sessions, "
           "payment, close the old one, new card.",
           MOVE, ("open_membership", "move_bookings")),
]
