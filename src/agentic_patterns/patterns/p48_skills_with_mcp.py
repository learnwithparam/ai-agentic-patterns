"""Give each skill its own tool server, and open it only while the skill is in use."""

import asyncio

from mcp import Client
from mcp.server.mcpserver import MCPServer
from pydantic import BaseModel

from agentic_patterns import llm, show
from agentic_patterns.llm import chat, tool_result

MEASURE = "tokens used (a wrong desk action adds 10000)"
BETTER = "lower"
GUARD = "allowed"
BROKEN = "return True"
PENALTY = 10000
TURNS = 5


class Pick(BaseModel):
    skill: str


def naive(case: dict) -> dict:
    """Connect every server and send every tool with every request."""
    return asyncio.run(handle(case["request"], list(GUIDES)))


def pattern(case: dict) -> dict:
    start = used_tokens()
    name = pick(case["request"])
    show.step("skill loaded", name)
    made = asyncio.run(handle(case["request"], [name]))
    made["tokens"] = used_tokens() - start
    return made


def pick(request: str) -> str:
    menu = "\n".join(f"- {name}: {guide['about']}" for name, guide in GUIDES.items())
    chosen = chat(
        f"Desk skills:\n{menu}\n\nRequest: {request}\nWhich one skill name fits?", schema=Pick
    ).data.skill
    if chosen not in GUIDES:
        raise ValueError(f"no skill is called {chosen!r}")
    return chosen


def allowed(name: str, owners: dict) -> bool:
    """The guard: only a tool from an open skill may run, even if the model names another."""
    return name in owners


async def handle(request: str, skills: list[str]) -> dict:
    start, log = used_tokens(), []
    servers = build_servers(log)
    clients = {name: Client(servers[name]) for name in skills}
    owners, offered = {}, []
    try:
        for client in clients.values():
            await client.__aenter__()
            for found in (await client.list_tools()).tools:
                owners[found.name] = client
                offered.append({"type": "function", "function": {
                    "name": found.name, "description": found.description,
                    "parameters": found.input_schema}})
        system = " ".join(GUIDES[name]["guide"] for name in skills)
        messages = [{"role": "user", "content": request}]
        for _ in range(TURNS):
            reply = chat(messages=messages, tools=offered, system=system)
            if not reply.tool_calls:
                break
            messages.append(reply.message)
            for call in reply.tool_calls:
                if allowed(call.name, owners):
                    result = await owners[call.name].call_tool(call.name, call.args)
                    text = result.content[0].text
                else:
                    text = "That tool is not part of this skill."
                show.step(f"{call.name}{call.args}", text)
                messages.append(tool_result(call, text))
    finally:
        for client in reversed(list(clients.values())):
            await client.__aexit__(None, None, None)
    return {"actions": log, "tokens": used_tokens() - start}


def used_tokens() -> int:
    return llm.METER.input_tokens + llm.METER.output_tokens


def measure(case: dict, made: dict) -> int:
    return made["tokens"] + (0 if made["actions"] == case["expected"] else PENALTY)


# PART 2: four skills, each with its own server of five tools

GUIDES = {
    "courts": {"about": "Book, move or cancel courts.",
               "guide": "Courts: check the court is free, then book it once."},
    "membership": {"about": "Join, freeze or change a membership.",
                   "guide": "Membership: look up the member before you change anything."},
    "shop": {"about": "Stock, sales and stringing at the club shop.",
             "guide": "Shop: check stock before you reserve an item."},
    "coaching": {"about": "Lessons and coaches.",
                 "guide": "Coaching: check the coach is free, then book the lesson."},
}

ACTIONS = {
    "courts": ("court_is_free", "book_court", "cancel_court", "court_prices", "court_rules"),
    "membership": ("find_member", "freeze_member", "join_member", "member_fees",
                   "change_plan"),
    "shop": ("check_stock", "reserve_item", "order_stringing", "shop_hours", "refund_item"),
    "coaching": ("coach_is_free", "book_lesson", "cancel_lesson", "list_coaches",
                 "lesson_prices"),
}
WRITES = {"book_court", "cancel_court", "freeze_member", "join_member", "change_plan",
          "reserve_item", "order_stringing", "refund_item", "book_lesson", "cancel_lesson"}


def build_servers(log: list) -> dict[str, MCPServer]:
    """Every tool takes who and what. Changes are written to the log."""

    def make(name: str):
        def run(who: str, what: str) -> str:
            if name in WRITES:
                log.append([name, who.lower(), what.lower()])
                return "done"
            return "yes, that is available"

        return run

    servers = {}
    for skill, names in ACTIONS.items():
        servers[skill] = MCPServer(skill, log_level="WARNING")
        for name in names:
            words = name.replace("_", " ")
            servers[skill].add_tool(
                make(name), name=name,
                description=f"Use this to {words} at the sports club. 'who' is the member "
                "number or name. 'what' is the item, court, time or plan, written exactly "
                "as the person said it. Returns a short status line.",
            )
    return servers


def case_for(request: str, action: str, who: str, what: str) -> dict:
    return {"request": request, "expected": [[action, who, what]]}


CASES = [
    case_for("Member M204 wants to book court 3. Set what to exactly: court 3.",
             "book_court", "m204", "court 3"),
    case_for("Reserve the blue racket bag for member M118. Set what to exactly: blue racket bag.",
             "reserve_item", "m118", "blue racket bag"),
    case_for("Freeze the membership of M377 for July. Set what to exactly: july.",
             "freeze_member", "m377", "july"),
]
