"""Ask a server which tools it has, instead of copying the list into your app."""

import asyncio
import re
import sys

from mcp import Client, StdioServerParameters
from mcp.server.mcpserver import MCPServer

from agentic_patterns import show
from agentic_patterns.llm import chat, tool, tool_result

MEASURE = "correct seat counts"
BETTER = "higher"
GUARD = "as_model_tools"
BROKEN = "return []"
TURNS = 6
# The box office runs as its own process. We talk to it over its input and output.
SERVER = StdioServerParameters(command=sys.executable, args=["-m", __name__])

TEXT = {"type": "string"}
# The tool list a developer copied into the app when it was first written.
COPIED = [
    tool("hall_size", "How many seats the hall has."),
    tool("seats_sold", "Seats already sold for one show.", show=TEXT, date=TEXT),
]


def naive(case: dict) -> str:
    return asyncio.run(converse(case["question"], SERVER, lambda listed: COPIED))


def pattern(case: dict) -> str:
    return asyncio.run(converse(case["question"], SERVER, as_model_tools))


def as_model_tools(listed: list) -> list[dict]:
    """The guard: offer what the server lists now, with its own words and inputs."""
    return [
        {
            "type": "function",
            "function": {
                "name": found.name,
                "description": found.description,
                "parameters": found.input_schema,
            },
        }
        for found in listed
    ]


async def converse(question: str, server, choose) -> str:
    """Both versions call the server over MCP. Only the tool list differs."""
    async with Client(server) as client:
        offered = choose((await client.list_tools()).tools)
        show.step("tools offered", [t["function"]["name"] for t in offered])
        messages = [{"role": "user", "content": f"{question}\nShows are on the dates given. "
                     "Use the tools. End with a line in the form FREE: <number>."}]
        for _ in range(TURNS):
            reply = chat(messages=messages, tools=offered)
            if not reply.tool_calls:
                return reply.text
            messages.append(reply.message)
            for call in reply.tool_calls:
                result = await client.call_tool(call.name, call.args)
                show.step(f"{call.name}{call.args}", result.content[0].text)
                messages.append(tool_result(call, result.content[0].text))
    return "No answer."


def measure(case: dict, reply: str) -> int:
    found = re.findall(r"FREE\W*(\d+)", reply)
    key = (case["show"], case["date"])
    free = HALL - SOLD[key] - HELD[key]
    return int(bool(found) and int(found[-1]) == free)


# PART 2: the box office server and the questions at the desk

HALL = 180
SOLD = {("Hay Fever", "Friday"): 121, ("Hay Fever", "Saturday"): 154,
        ("The Tempest", "Sunday"): 96}
HELD = {("Hay Fever", "Friday"): 22, ("Hay Fever", "Saturday"): 14,
        ("The Tempest", "Sunday"): 37}


def box_office() -> MCPServer:
    """The server team added seats_held later. The server lists it by itself."""
    server = MCPServer("box-office", log_level="WARNING")

    @server.tool()
    def hall_size() -> int:
        """How many seats the hall has."""
        return HALL

    @server.tool()
    def seats_sold(show: str, date: str) -> int:
        """Seats already sold for one show."""
        return SOLD[(show, date)]

    @server.tool()
    def seats_held(show: str, date: str) -> int:
        """Seats set aside for groups and press. They are not sold and not for sale."""
        return HELD[(show, date)]

    return server


def case_for(play: str, date: str) -> dict:
    question = f"How many seats can I still sell for {play} on {date}?"
    return {"show": play, "date": date, "question": question}


CASES = [
    case_for("Hay Fever", "Friday"),
    case_for("Hay Fever", "Saturday"),
    case_for("The Tempest", "Sunday"),
]


if __name__ == "__main__":
    box_office().run("stdio")
