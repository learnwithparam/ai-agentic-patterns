"""Talk to another company's agent as a task with states, not as one question and answer."""

import asyncio
import json
import socket
import threading
import time

import uvicorn
from a2a.client import ClientConfig, create_client
from a2a.helpers import (
    get_data_parts,
    get_message_text,
    new_data_message,
    new_task_from_user_message,
)
from a2a.server.agent_execution import AgentExecutor
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore, TaskUpdater
from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentInterface,
    AgentSkill,
    GetTaskRequest,
    Part,
    SendMessageRequest,
    Task,
    TaskState,
)
from google.protobuf.json_format import MessageToDict, ParseDict
from google.protobuf.struct_pb2 import Value
from pydantic import BaseModel
from starlette.applications import Starlette

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "correct quotes"
BETTER = "higher"
GUARD = "finished"
BROKEN = "return True"
FINAL = {TaskState.TASK_STATE_COMPLETED, TaskState.TASK_STATE_REJECTED,
         TaskState.TASK_STATE_FAILED}
WAIT = 0.3  # how long the partner spends on each step, in seconds


class Load(BaseModel):
    origin: str
    destination: str
    pallets: int
    kg: int


class Price(BaseModel):
    price_eur: int  # 0 when the partner gave no price


def naive(case: dict) -> int:
    """Send the load, read the first reply, take the price from it."""
    load = read_load(case["order"])
    with partner(case) as url:
        task = asyncio.run(first_reply(url, load))
    show.step("partner replied", task)
    return chat(
        f"A freight partner replied to our price request:\n{json.dumps(task)}\n\n"
        "What price in euros are they quoting us? Use 0 if they quote none.",
        schema=Price,
    ).data.price_eur


def pattern(case: dict) -> int:
    load = read_load(case["order"])
    with partner(case) as url:
        return asyncio.run(follow_task(url, load, case["order"]))


async def first_reply(url: str, load: Load) -> dict:
    client = await connect(url)
    try:
        return MessageToDict(await send(client, load.model_dump()))
    finally:
        await client.close()


async def follow_task(url: str, load: Load, order: str) -> int:
    """Read the card, send the load, then follow the task until its state is final."""
    client = await connect(url)
    try:
        task = await send(client, load.model_dump())
        for _ in range(20):
            state = task.status.state
            show.step("task state", TaskState.Name(state))
            if finished(task):
                return price_of(task)
            if state == TaskState.TASK_STATE_INPUT_REQUIRED:
                task = await answer(client, task, order)
            else:
                await asyncio.sleep(WAIT)
                task = await client.get_task(GetTaskRequest(id=task.id))
    finally:
        await client.close()
    raise RuntimeError("the partner task never finished")


def finished(task: Task) -> bool:
    """The guard: a task counts only when its state says it is over."""
    return task.status.state in FINAL


async def answer(client, task: Task, order: str) -> Task:
    question = get_message_text(task.status.message)
    reply = chat(f"Order:\n{order}\n\nAnswer yes or no only: {question}").text
    show.step("our answer", reply)
    return await send(client, {"answer": reply.split()[0].strip(" .,!").lower()}, task.id)


def price_of(task: Task) -> int:
    """The price lives in the finished task's result, never in a status note."""
    if task.status.state != TaskState.TASK_STATE_COMPLETED:
        return 0
    return int(get_data_parts(task.artifacts[0].parts)[0]["price_eur"])


async def connect(url: str):
    """The client reads the agent card first. polling=True returns the task at once."""
    return await create_client(url, ClientConfig(streaming=False, polling=True))


async def send(client, data: dict, task_id: str = "") -> Task:
    message = new_data_message(data, task_id=task_id or None, role=1)
    async for response in client.send_message(SendMessageRequest(message=message)):
        return response.task
    raise RuntimeError("the partner sent no reply")


def read_load(order: str) -> Load:
    return chat(
        f"{order}\n\nGive the pickup town, the delivery town, the number of pallets "
        "and the total weight in kg.",
        schema=Load,
    ).data


def measure(case: dict, price: int) -> int:
    return int(price == case["price"])


# PART 2: the partner's agent, a real A2A server on a local port


class Freight(AgentExecutor):
    """The partner's side. What it does for each case is fixed, so runs can be compared."""

    def __init__(self, case: dict):
        self.case = case

    async def execute(self, context, event_queue) -> None:
        if context.current_task is None:
            await event_queue.enqueue_event(new_task_from_user_message(context.message))
        updater = TaskUpdater(event_queue, context.task_id, context.context_id)
        data = get_data_parts(context.message.parts)[0]
        steps = self.case["partner"]
        if "answer" in data:
            steps = steps[1:]
        for state, note in steps:
            message = updater.new_agent_message([Part(text=note)]) if note else None
            if state == "REJECTED":
                return await updater.reject(message)
            if state == "INPUT_REQUIRED":
                return await updater.requires_input(message)
            if state == "WORKING":
                await updater.start_work(message)
                await asyncio.sleep(WAIT)
        wrong = data.get("answer") not in (None, self.case.get("answer"))
        price = self.case["price"] + (95 if wrong else 0)
        await updater.add_artifact([Part(data=ParseDict({"price_eur": price}, Value()))])
        await updater.complete()

    async def cancel(self, context, event_queue) -> None:
        await TaskUpdater(event_queue, context.task_id, context.context_id).cancel()


def card(url: str) -> AgentCard:
    return AgentCard(
        name="Northline Freight agent",
        description="Prices pallet loads between towns.",
        version="1.0",
        supported_interfaces=[
            AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")
        ],
        capabilities=AgentCapabilities(),
        default_input_modes=["application/json"],
        default_output_modes=["application/json"],
        skills=[AgentSkill(id="quote", name="Price a pallet load",
                           description="One price in euros.", tags=["freight"])],
    )


class partner:
    """Run the partner's agent on a free local port while the block runs."""

    def __init__(self, case: dict):
        self.socket = socket.socket()
        self.socket.bind(("127.0.0.1", 0))
        self.url = f"http://127.0.0.1:{self.socket.getsockname()[1]}"
        handler = DefaultRequestHandler(Freight(case), InMemoryTaskStore(), card(self.url))
        app = Starlette(routes=[*create_agent_card_routes(card(self.url)),
                                *create_jsonrpc_routes(handler, "/")])
        self.server = uvicorn.Server(uvicorn.Config(app, log_level="critical"))
        self.thread = threading.Thread(
            target=self.server.run, kwargs={"sockets": [self.socket]}, daemon=True
        )

    def __enter__(self) -> str:
        self.thread.start()
        deadline = time.monotonic() + 10
        while not self.server.started:
            if time.monotonic() > deadline:
                raise RuntimeError("the partner server did not start")
            time.sleep(0.02)
        return self.url

    def __exit__(self, *error):
        self.server.should_exit = True
        self.thread.join(timeout=10)


CASES = [
    {
        "order": "We need 6 pallets of ceramic tiles, 3,900 kg in total, moved from Porto "
        "to Lyon next week.",
        "partner": [
            ("WORKING", "Checking lorry space. Our Porto lane rates start at 640 euros."),
            ("WORKING", "Still checking."),
            ("COMPLETED", ""),
        ],
        "price": 1185,
    },
    {
        "order": "Please price 2 pallets of shop fittings, 480 kg, from Ghent to Basel. The "
        "shop has no loading dock and no forklift, so the lorry needs a tail lift.",
        "partner": [
            ("INPUT_REQUIRED", "Do you need a tail lift at delivery? Dock rate is 410 euros."),
            ("COMPLETED", ""),
        ],
        "answer": "yes",
        "price": 505,
    },
    {
        "order": "One pallet of loose lithium batteries, 300 kg, from Turin to Graz.",
        "partner": [
            ("REJECTED", "We cannot carry loose lithium batteries. General goods from 290 euros."),
        ],
        "price": 0,
    },
]
