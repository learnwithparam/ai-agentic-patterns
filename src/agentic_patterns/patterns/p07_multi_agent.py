"""Give each part of the job to its own agent, and check each part in code."""

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "leaflet checks passed"
BETTER = "higher"
GUARD = "stop_problems"
BROKEN = "return []"
SHORTEST, LONGEST = 28, 36
TRIES = 3


def naive(case: dict) -> dict:
    """One agent writes the whole leaflet in one reply."""
    stops = "\n".join(fact_line(stop) for stop in case["stops"])
    leaflet = chat(
        f"Write a walking tour leaflet for: {case['tour']}.\n{stops}\n\n"
        "Start with one line that gives the total ticket price. Then one block per stop. "
        f"Each block starts with '## ' and the stop name. {STOP_RULES}",
    ).text
    return split_leaflet(leaflet, case["stops"])


def pattern(case: dict) -> dict:
    blocks = {}
    for stop in case["stops"]:
        blocks[stop["name"]] = stop_writer(stop)
        if blocks[stop["name"]]:
            show.step(f"writer for {stop['name']}", f"{len(blocks[stop['name']].split())} words")
    total = sum(stop["price"] for stop in case["stops"])
    show.step("code adds up the tickets", total)
    return {"intro": intro_writer(case["tour"], total), "blocks": blocks}


def stop_writer(stop: dict) -> str:
    """One agent, one stop. It sees nothing about the other stops."""
    prompt = (
        f"Write one block of a walking tour leaflet about this stop only.\n{fact_line(stop)}\n"
        f"{STOP_RULES}"
    )
    for _ in range(TRIES):
        text = chat(prompt).text
        problems = stop_problems(text, stop)
        if not problems:
            return text
        show.step("block refused", problems)
        prompt += f"\n\nYour last block:\n{text}\nProblems: {', '.join(problems)}.{advice(text)}"
    show.step("never passed, so this block is left out", stop["name"])
    return ""


def advice(text: str) -> str:
    """Say what to do, not only what is wrong. Models count words badly."""
    extra = len(text.split()) - LONGEST
    return f" Rewrite it with {extra + 6} fewer words." if extra > 0 else " Write it again."


def intro_writer(tour: str, total: int) -> str:
    """A second kind of agent. It gets the total from code and never sums."""
    return chat(
        f"Write one short opening line for the walking tour '{tour}'. "
        f"It must say that all tickets together cost ${total}. Reply with the line only."
    ).text


def stop_problems(text: str, stop: dict) -> list[str]:
    """The guard: each block is checked on its own before it joins the leaflet."""
    plain = text.lower()
    words = len([word for word in text.split() if any(c.isalnum() for c in word)])
    found = []
    if not SHORTEST <= words <= LONGEST:
        found.append(f"{words} words, need {SHORTEST} to {LONGEST}")
    if stop["opens"] not in plain:
        found.append(f"opening time {stop['opens']} is missing")
    price = f"${stop['price']}" if stop["price"] else "free"
    if price not in plain:
        found.append(f"price {price} is missing")
    access = "step-free" if stop["step_free"] else "has steps"
    if access not in plain:
        found.append(f"the words '{access}' are missing")
    return found


def split_leaflet(leaflet: str, stops: list[dict]) -> dict:
    """Cut one long reply into the intro and one block per stop."""
    parts = leaflet.split("## ")
    blocks = {}
    for stop in stops:
        part = next((p for p in parts[1:] if stop["name"].lower() in p.split("\n")[0].lower()), "")
        blocks[stop["name"]] = part.partition("\n")[2].strip().removesuffix("---").strip()
    return {"intro": parts[0], "blocks": blocks}


def fact_line(stop: dict) -> str:
    access = "step-free" if stop["step_free"] else "has steps"
    price = f"${stop['price']}" if stop["price"] else "free"
    return (
        f"- {stop['name']}: opens {stop['opens']}, ticket {price}, {access}. "
        f"{stop['story']}"
    )


def measure(case: dict, leaflet: dict) -> int:
    """One point per stop block that passes every rule, and one for the right total."""
    total = sum(stop["price"] for stop in case["stops"])
    passed = sum(
        not stop_problems(leaflet["blocks"][stop["name"]], stop) for stop in case["stops"]
    )
    return passed + (f"${total}" in leaflet["intro"])


# PART 2: the house rules and the tours

STOP_RULES = (
    f"A block must be {SHORTEST} to {LONGEST} words long. Give the opening time exactly as "
    "written. Give the ticket price with a $ sign, or the word 'free'. Use the exact words "
    "'step-free' or 'has steps'. No headings or bullet points inside the block."
)


def _stop(name: str, opens: str, price: int, step_free: bool, story: str) -> dict:
    return {"name": name, "opens": opens, "price": price, "step_free": step_free, "story": story}


CASES = [
    {
        "tour": "Harbour mornings",
        "stops": [
            _stop("Fish Market", "6:30", 0, True, "Boats still unload here on weekdays."),
            _stop("Signal Tower", "9:00", 7, False, "Flags here once warned ships of storms."),
            _stop("Rope Works", "10:15", 5, True, "The long shed is where cables were twisted."),
            _stop("Pilot House", "11:00", 4, False, "Pilots slept here between tides."),
            _stop("Lighthouse Garden", "8:45", 3, True, "The keeper grew leeks behind the wall."),
        ],
    },
    {
        "tour": "Old mill quarter",
        "stops": [
            _stop("Weavers' Row", "8:00", 0, True, "Big top windows gave light to home looms."),
            _stop("Boiler Hall", "10:30", 9, False, "One engine drove four floors of machines."),
            _stop("Dye Yard", "9:45", 6, True, "The canal once ran blue on Mondays."),
            _stop("Clock Chapel", "11:15", 0, False, "Mill bells set the town's hours."),
            _stop("Cotton Store", "12:00", 8, True, "Bales arrived here by narrow boat."),
        ],
    },
]
