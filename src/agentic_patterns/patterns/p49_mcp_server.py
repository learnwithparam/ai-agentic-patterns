"""Build a server that answers the real questions, not one that dumps the table."""

import asyncio
import re
import sys

from mcp import Client, StdioServerParameters
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from agentic_patterns import show
from agentic_patterns.llm import chat, tool_result

MEASURE = "correct answers from the records"
BETTER = "higher"
REPEATS = 3  # the gap is small, so every case runs three times
GUARD = "rows_for"
BROKEN = "return [row for row in RECORDS if row[0] == frame]"
TURNS = 4


def naive(case: dict) -> list[str]:
    """The first server most people write: one tool that returns everything."""
    return run_all(case, "dump")


def pattern(case: dict) -> list[str]:
    return run_all(case, "shop")


def run_all(case: dict, kind: str) -> list[str]:
    # The server is a separate process. The client talks to it over its input and output.
    server = StdioServerParameters(command=sys.executable, args=["-m", __name__, kind])
    return [asyncio.run(converse(question, server)) for question, _ in case["questions"]]


async def converse(question: str, server) -> str:
    async with Client(server) as client:
        offered = [{"type": "function", "function": {
            "name": found.name, "description": found.description,
            "parameters": found.input_schema}} for found in (await client.list_tools()).tools]
        start = f"{question}\nEnd with the answer on its own line."
        # A server may also give ready-made text: a resource to read and a prompt to use.
        if (await client.list_prompts()).prompts:
            prompt = await client.get_prompt("ask_about_bike", {"question": question})
            prices = await client.read_resource("shop://price-list")
            start = f"{prompt.messages[0].content.text}\n{prices.contents[0].text}"
        messages = [{"role": "user", "content": start}]
        for _ in range(TURNS):
            reply = chat(messages=messages, tools=offered, max_tokens=4000)
            if not reply.tool_calls:
                return reply.text
            messages.append(reply.message)
            for call in reply.tool_calls:
                result = await client.call_tool(call.name, call.args)
                show.step(f"{call.name}{call.args}", result.content[0].text[:80])
                messages.append(tool_result(call, result.content[0].text))
    return "no answer"


def rows_for(frame: str) -> list[tuple]:
    """The guard: an unknown frame number is an error, never an empty history."""
    rows = [row for row in RECORDS if row[0] == frame.upper()]
    if not rows:
        # The server passes on the words of a ToolError. It hides those of any other error.
        raise ToolError(f"no bike with frame {frame!r}. Frames look like BX-1041.")
    return rows


def shop_server() -> MCPServer:
    server = MCPServer("bike-shop", log_level="WARNING")

    @server.tool()
    def bike_history(frame: str) -> dict:
        """One bike's services, with totals already added up by code."""
        rows = rows_for(frame)
        jobs = sorted({job for _, _, job, _ in rows})
        return {
            "visits": len(rows),
            "total_spent": sum(price for *_, price in rows),
            "last_visit": max(date for _, date, _, _ in rows),
            "count_by_job": {job: sum(r[2] == job for r in rows) for job in jobs},
        }

    @server.resource("shop://price-list")
    def price_list() -> str:
        """The shop's prices in pounds."""
        return "Prices: " + ", ".join(f"{job} {price}" for job, price in PRICES.items())

    @server.prompt()
    def ask_about_bike(question: str) -> str:
        """How to answer a customer about their bike."""
        return f"{question}\nUse the bike history tool. End with the answer on its own line."

    return server


def dump_server() -> MCPServer:
    server = MCPServer("bike-shop-dump", log_level="WARNING")

    @server.tool()
    def all_records() -> str:
        """Every service record: frame, date, job, price in pounds."""
        return "\n".join(f"{f},{d},{j},{p}" for f, d, j, p in RECORDS)

    return server


def measure(case: dict, answers: list[str]) -> int:
    right = 0
    for got, (_, want) in zip(answers, case["questions"], strict=True):
        numbers = re.findall(r"\d{4}-\d\d-\d\d|\d+", got.replace(",", ""))
        right += bool(numbers) and numbers[-1] == want
    return right


# PART 2: two years of service records and the questions at the counter

PRICES = {"brake pads": 18, "chain": 27, "full service": 65, "puncture": 12, "gears": 34}


def records() -> list[tuple]:
    """The same 240 rows every time, spread over 8 bikes."""
    jobs = list(PRICES)
    rows = []
    for n in range(240):
        frame = f"BX-{1041 + (n * 5 + n // 11) % 8}"
        date = f"{2024 + n // 120}-{1 + (n // 10) % 12:02d}-{1 + (n * 3) % 28:02d}"
        job = jobs[(n * 3 + n // 7) % 5]
        rows.append((frame, date, job, PRICES[job]))
    return rows


RECORDS = records()


def total(frame: str) -> str:
    return str(sum(price for f, *_, price in RECORDS if f == frame))


def count(frame: str, job: str) -> str:
    return str(sum(f == frame and j == job for f, _, j, _ in RECORDS))


def last(frame: str) -> str:
    return max(date for f, date, *_ in RECORDS if f == frame)


CASES = [
    {"questions": [
        ("How much has been spent on bike BX-1041 in total, in pounds?", total("BX-1041")),
        ("How many chain jobs has bike BX-1044 had?", count("BX-1044", "chain")),
    ]},
    {"questions": [
        ("How much has been spent on bike BX-1046 in total, in pounds?", total("BX-1046")),
        ("What date was the last visit of bike BX-1042? Use YYYY-MM-DD.", last("BX-1042")),
    ]},
    {"questions": [
        ("How many brake pads jobs has bike BX-1048 had?", count("BX-1048", "brake pads")),
        ("How much has been spent on bike BX-1043 in total, in pounds?", total("BX-1043")),
    ]},
]


if __name__ == "__main__":
    (dump_server() if sys.argv[1:] == ["dump"] else shop_server()).run("stdio")
