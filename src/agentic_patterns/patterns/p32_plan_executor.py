"""One request writes the plan. Plain code carries it out, and asks again only on failure."""

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import METER, chat, tool, tool_result

MEASURE = "tokens the model had to read"
BETTER = "lower"
GUARD = "unknown_steps"
BROKEN = "return []"
TURNS = 20


class Step(BaseModel):
    action: str
    value: str


class Plan(BaseModel):
    steps: list[Step]


def naive(case: dict) -> dict:
    """An agent loop: the model decides one move, reads the result, decides again."""
    room, start = Room(case), METER.input_tokens
    messages = [{"role": "user", "content": brief(case)}]
    for _ in range(TURNS):
        reply = chat(messages=messages, tools=TOOLS)
        if not reply.tool_calls:
            break
        messages.append(reply.message)
        for call in reply.tool_calls:
            result = room.act(call.name, call.args.get("value", ""))
            messages.append(tool_result(call, result))
    return {"ready": room.ready, "tokens_read": METER.input_tokens - start}


def pattern(case: dict) -> dict:
    room, start = Room(case), METER.input_tokens
    prompt = f"{brief(case)}\n\nWrite the full list of steps. Actions:\n{menu()}"
    for _ in range(3):
        plan = checked_plan(prompt)
        failed = run_plan(room, plan)
        if not failed:
            break
        prompt += f"\n\nDone so far: {room.ready}. This failed: {failed}. Plan the rest."
    return {"ready": room.ready, "tokens_read": METER.input_tokens - start}


def checked_plan(prompt: str) -> list[Step]:
    for _ in range(2):
        plan = chat(prompt, schema=Plan).data.steps
        bad = unknown_steps(plan)
        if not bad:
            return plan
        prompt += f"\nThese actions do not exist: {bad}."
    raise RuntimeError("the plan used actions that do not exist, so nothing was run")


def unknown_steps(plan: list[Step]) -> list[str]:
    """The guard: the whole plan is checked before the first step runs."""
    return [step.action for step in plan if step.action not in ACTIONS]


def run_plan(room: "Room", plan: list[Step]) -> str:
    """The executor has no model. It stops at the first failure."""
    for step in plan:
        result = room.act(step.action, step.value)
        show.step(f"{step.action} {step.value}", result)
        if result.startswith("FAILED"):
            return f"{step.action}: {result}"
    return ""


class Room:
    def __init__(self, case: dict):
        self.broken = case["broken"]
        self.ready: dict[str, str] = {}

    def act(self, action: str, value: str) -> str:
        if action not in ACTIONS:
            return f"FAILED: no action {action}"
        if action == "connect_screen" and value.strip().lower() == self.broken:
            return f"FAILED: the {self.broken} does not turn on. Try another screen."
        self.ready[action] = value
        return "ok"


def brief(case: dict) -> str:
    return f"Get the meeting room ready. {case['request']}"


def menu() -> str:
    return "\n".join(f"{name}: {about}" for name, about in ACTIONS.items())


def measure(case: dict, made: dict) -> int:
    """Tokens read. Each need left unmet costs as much as a very long run."""
    unmet = [need for need in NEEDS if need not in made["ready"]]
    if made["ready"].get("connect_screen", "").strip().lower() == case["broken"]:
        unmet.append("working screen")
    return made["tokens_read"] + 20_000 * len(unmet)


# PART 2: the actions and the meetings

ACTIONS = {
    "set_chairs": "value is the number of chairs",
    "arrange_tables": "value is the layout: boardroom, classroom or horseshoe",
    "connect_screen": "value is one of: projector, wall tv, portable screen",
    "set_temperature": "value is degrees",
    "order_coffee": "value is the number of cups",
    "print_name_cards": "value is the number of cards",
    "place_microphones": "value is the number of microphones",
    "post_door_sign": "value is the text of the sign",
}
NEEDS = list(ACTIONS)
TOOLS = [
    tool(name, about, value={"type": "string"}) for name, about in ACTIONS.items()
]

CASES = [
    {"broken": "projector", "request": "A board meeting for 9 people at a boardroom table. Use "
     "the projector if it works. 21 degrees, coffee for everyone twice, name cards, two "
     "microphones and a sign saying 'Board in session'."},
    {"broken": "wall tv", "request": "A training day for 16 in classroom rows, shown on the "
     "wall tv if it works. 20 degrees, one coffee each, name cards, one microphone and a sign "
     "saying 'Training'."},
    {"broken": "projector", "request": "A client pitch for 7, horseshoe layout, projector "
     "preferred. 22 degrees, coffee for 7, name cards, no more than one microphone and a sign "
     "saying 'Welcome'."},
]
