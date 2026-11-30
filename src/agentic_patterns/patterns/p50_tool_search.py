"""Give the model one search tool and load only the tools it finds."""

import re

from agentic_patterns import llm, show
from agentic_patterns.llm import chat, tool, tool_result

MEASURE = "tokens used (a wrong action adds 10000)"
BETTER = "lower"
GUARD = "may_call"
BROKEN = "return True"
PENALTY = 10000
LOAD = 4
TURNS = 5
TEXT = {"type": "string"}
FIND = tool("find_tools", "Search the city's tools. Use a few plain words.", query=TEXT)
SYSTEM = "You run a city help line. Act with one tool, using the caller's address."


def naive(case: dict) -> dict:
    """Send the whole tool list with every request."""
    return handle(case["call"], offered=list(TOOLS.values()), search=False)


def pattern(case: dict) -> dict:
    return handle(case["call"], offered=[FIND], search=True)


def handle(request: str, offered: list[dict], search: bool) -> dict:
    start = used_tokens()
    loaded = {t["function"]["name"] for t in offered}
    messages = [{"role": "user", "content": request}]
    for _ in range(TURNS):
        reply = chat(messages=messages, tools=offered, system=SYSTEM)
        if not reply.tool_calls:
            break
        messages.append(reply.message)
        for call in reply.tool_calls:
            if search and call.name == "find_tools":
                found = find(call.args["query"])
                show.step(f"search '{call.args['query']}'", found)
                offered = offered + [TOOLS[n] for n in found if n not in loaded]
                loaded |= set(found)
                messages.append(tool_result(call, f"Now loaded: {', '.join(found)}"))
            elif may_call(call.name, loaded):
                show.step("action", call.name)
                return {"action": call.name, "tokens": used_tokens() - start}
            else:
                messages.append(tool_result(call, "Not loaded. Search for it first."))
    return {"action": None, "tokens": used_tokens() - start}


def may_call(name: str, loaded: set[str]) -> bool:
    """The guard: a tool the model has not loaded cannot run."""
    return name in loaded and name in TOOLS


def find(query: str) -> list[str]:
    """Rank tools by the words they share with the query. Plain code, no model."""
    wanted = words(query)

    def score(name: str) -> int:
        about = TOOLS[name]["function"]["description"]
        return len(wanted & words(f"{name.replace('_', ' ')} {about}"))

    ranked = sorted(TOOLS, key=score, reverse=True)
    return [name for name in ranked[:LOAD] if score(name)]


def words(text: str) -> set[str]:
    return {w.rstrip("s") for w in re.findall(r"[a-z]+", text.lower())} - {"a", "the", "for"}


def used_tokens() -> int:
    return llm.METER.input_tokens + llm.METER.output_tokens


def measure(case: dict, made: dict) -> int:
    return made["tokens"] + (0 if made["action"] == case["tool"] else PENALTY)


# PART 2: forty city services and three callers

SERVICES = {
    "report_pothole": "a hole in a road surface",
    "report_streetlight": "a street light that is out or flickering",
    "report_missed_bin": "a bin that was not emptied on collection day",
    "order_new_bin": "a new or replacement rubbish bin",
    "book_bulky_waste": "collection of large items such as a sofa or fridge",
    "report_fly_tipping": "rubbish dumped illegally on public land",
    "report_graffiti": "paint or writing on public walls",
    "report_fallen_tree": "a fallen tree or large branch blocking the way",
    "request_tree_pruning": "pruning of an overgrown council tree",
    "report_blocked_drain": "a blocked road drain or gully with standing water",
    "report_water_leak": "water leaking from a pipe in the street",
    "report_dead_animal": "removal of a dead animal from a road",
    "report_stray_dog": "a loose dog with no owner nearby",
    "report_noise": "loud noise from neighbours or building work",
    "report_abandoned_car": "a car left unused on the street for weeks",
    "report_parking_offence": "a car parked where it must not be",
    "apply_parking_permit": "a resident parking permit",
    "appeal_parking_fine": "an appeal against a parking ticket",
    "pay_council_tax": "payment of a council tax bill",
    "change_tax_address": "a change of address on a council tax account",
    "apply_tax_discount": "a council tax discount for living alone or studying",
    "book_marriage_room": "a room for a wedding ceremony",
    "register_birth": "an appointment to register a new baby",
    "register_death": "an appointment to register a death",
    "order_certificate": "a copy of a birth or marriage certificate",
    "join_library": "a library card",
    "renew_library_book": "more time on a borrowed library book",
    "book_swim_lesson": "a swimming lesson at the city pool",
    "hire_sports_pitch": "hire of a football or cricket pitch",
    "book_allotment": "a place on the waiting list for a garden allotment",
    "apply_school_place": "a school place for a child",
    "apply_free_meals": "free school meals",
    "apply_bus_pass": "a bus pass for an older or disabled person",
    "report_unsafe_playground": "broken equipment in a playground",
    "report_park_litter": "litter or full bins in a park",
    "request_grit": "grit on an icy road or path",
    "apply_street_party": "closing a street for a party",
    "apply_market_stall": "a licence for a market stall",
    "report_food_hygiene": "a dirty food business",
    "report_pests": "rats or wasps on public land",
}

TOOLS = {
    name: tool(name, f"Use for {about}. Records the request and gives back a case number.",
               address=TEXT, details=TEXT)
    for name, about in SERVICES.items()
}

CASES = [
    {"call": "The light outside 14 Birch Road has been dark for three nights.",
     "tool": "report_streetlight"},
    {"call": "I live at 2 Hill Row. An old sofa needs taking away, it is too big for my bin.",
     "tool": "book_bulky_waste"},
    {"call": "At 9 Canal Street someone's car has not moved since the summer and has flat "
     "tyres.", "tool": "report_abandoned_car"},
]
