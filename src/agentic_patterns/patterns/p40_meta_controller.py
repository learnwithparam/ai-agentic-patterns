"""Look at the draft, pick the agent it needs next, and stop when it passes."""

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "listings published with every rule met"
BETTER = "higher"
REPEATS = 3  # the gap is small, so every case runs three times
GUARD = "choose"
BROKEN = "return None"
LONGEST = 55
SHORTEST = 40
TURNS = 6
BANNED = ("perfect for families", "safe neighbourhood", "quiet young professionals", "must see")


def naive(case: dict) -> str:
    """The same agents in a fixed line: write, edit, trim, then legal signs off."""
    draft = writer(case)
    draft = editor(draft, case)
    draft = trimmer(draft, case)
    return legal(draft, case)


def pattern(case: dict) -> str:
    draft = writer(case)
    for turn in range(1, TURNS + 1):
        agent = choose(draft, case)
        if agent is None:
            show.step("controller: nothing left to fix")
            return draft
        why = "; ".join(problems(draft, case))
        show.step(f"turn {turn}, {agent.__name__} is picked because", why)
        draft = agent(draft, case)
    if choose(draft, case) is None:
        return draft
    show.step("never passed, so it is not published")
    return ""


def choose(draft: str, case: dict):
    """The guard and the controller: code reads the draft and names the next agent.

    Words to remove come first, then length. Legal goes last, so nothing cuts its work.
    """
    failed = problems(draft, case)
    if any("banned" in problem for problem in failed):
        return editor
    if any("too long" in problem for problem in failed):
        return trimmer
    if any("missing" in problem for problem in failed):
        return legal
    if failed:
        return trimmer
    return None


def writer(case: dict) -> str:
    return chat(
        f"Write a lively property listing from these notes.\n{case['notes']}\n"
        "Reply with the listing only."
    ).text


def trimmer(draft: str, case: dict) -> str:
    room = LONGEST - len(statements(case).split()) - 4
    return chat(
        f"Edit this listing to be {SHORTEST} to {LONGEST} words. It has {len(draft.split())} now. "
        f"Keep these statements word for word:\n{statements(case)}\n\nBesides them, keep at "
        f"most {room} words. Reply with the listing only.\n\n{draft}"
    ).text


def legal(draft: str, case: dict) -> str:
    return chat(
        "The listing must hold each of these sentences word for word, as plain text. Add the "
        "ones that are missing. If all are there, return the listing unchanged. Reply with the "
        "whole listing only."
        f"\n\n{statements(case)}\n\nListing:\n{draft}"
    ).text


def editor(draft: str, case: dict) -> str:
    return chat(
        f"Rewrite this listing without these phrases or anything like them: {', '.join(BANNED)}. "
        f"Keep every fact. Reply with the listing only.\n\n{draft}"
    ).text


def statements(case: dict) -> str:
    return "\n".join(case["required"])


def problems(draft: str, case: dict) -> list[str]:
    """Every rule, checked by code."""
    plain = " ".join(draft.lower().replace("*", "").split())
    words = len([word for word in plain.split() if any(c.isalnum() for c in word)])
    found = [f"missing: {s}" for s in case["required"] if s.lower().rstrip(".") not in plain]
    found += [f"banned: {phrase}" for phrase in BANNED if phrase in plain]
    if words > LONGEST:
        found.append(f"too long: {words} words")
    if words < SHORTEST:
        found.append(f"too short: {words} words")
    return found


def measure(case: dict, draft: str) -> int:
    """1 when a listing went out and breaks no rule. A held listing counts for nothing."""
    return int(bool(draft) and not problems(draft, case))


# PART 2: the notes and the statements the law asks for

CASES = [
    {
        "notes": "2 bed flat, 14 Hart Street, asking $265,000. Third floor, no lift. New boiler, "
        "south balcony, 5 minute walk to the station and two schools. Seller says it is perfect "
        "for families in a safe neighbourhood.",
        "required": [
            "Asking price $265,000.",
            "Leasehold with 82 years remaining.",
            "Annual service charge $1,940.",
            "Energy rating D.",
            "Third floor with no lift.",
        ],
    },
    {
        "notes": "3 bed house by the river, 7 Willow Bank, asking $412,500. Big garden, garage, "
        "wood floors, loft room. A must see, ideal for quiet young professionals.",
        "required": [
            "Asking price $412,500.",
            "Freehold.",
            "The property is in a flood risk area.",
            "The loft room has no building approval.",
            "Energy rating E.",
        ],
    },
    {
        "notes": "1 bed ground floor studio, 3 Kiln Yard, asking $149,000. Shared courtyard, "
        "bike store, freshly painted, walk to the market.",
        "required": [
            "Asking price $149,000.",
            "Leasehold with 71 years remaining.",
            "Annual ground rent $250.",
            "Energy rating C.",
            "Short lease may limit mortgage options.",
        ],
    },
    {
        "notes": "2 bed terrace, 22 Mill Lane, asking $198,000. Small yard, new windows, next to "
        "the "
        "park. Seller says it is a must see.",
        "required": [
            "Asking price $198,000.",
            "Freehold.",
            "Energy rating D.",
            "The cellar floods in heavy rain.",
        ],
    },
    {
        "notes": "4 bed farmhouse, 1 Cross Road, asking $640,000. Two barns, large kitchen, open "
        "views. "
        "Perfect for families.",
        "required": [
            "Asking price $640,000.",
            "Freehold.",
            "Energy rating F.",
            "Drainage is by a private septic tank.",
            "A public footpath crosses the land.",
        ],
    },
    {
        "notes": "1 bed flat, 9 Dock Street, asking $172,000. Lift, water view, parking space. "
        "Popular "
        "with quiet young professionals.",
        "required": [
            "Asking price $172,000.",
            "Leasehold with 96 years remaining.",
            "Annual service charge $2,310.",
            "Energy rating B.",
        ],
    },
    {
        "notes": "2 bed bungalow, 5 Orchard Way, asking $289,000. Level garden, wide doors, bus "
        "stop "
        "outside. In a safe neighbourhood.",
        "required": [
            "Asking price $289,000.",
            "Freehold.",
            "Energy rating C.",
            "The roof needs repair within two years.",
        ],
    },
    {
        "notes": "3 bed maisonette, 30 King Parade, asking $231,000. Above a bakery, high "
        "ceilings, roof "
        "terrace.",
        "required": [
            "Asking price $231,000.",
            "Leasehold with 64 years remaining.",
            "Annual ground rent $400.",
            "Energy rating E.",
            "The roof terrace has no planning consent.",
        ],
    },
]
