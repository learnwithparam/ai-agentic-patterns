"""Talk to another company's agent as a task with states, not as one question and answer."""

import json
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import requests
from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "correct quotes"
BETTER = "higher"
GUARD = "finished"
BROKEN = "return True"
FINAL = {"TASK_STATE_COMPLETED", "TASK_STATE_REJECTED", "TASK_STATE_FAILED"}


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
        task = send(url, load.model_dump())
    show.step("partner replied", task)
    return chat(
        f"A freight partner replied to our price request:\n{json.dumps(task)}\n\n"
        "What price in euros are they quoting us? Use 0 if they quote none.",
        schema=Price,
    ).data.price_eur


def pattern(case: dict) -> int:
    load = read_load(case["order"])
    with partner(case) as url:
        card = requests.get(f"{url}/.well-known/agent-card.json", timeout=10).json()
        show.step("agent card", f"{card['name']}: {card['skills'][0]['name']}")
        task = send(url, load.model_dump())
        for _ in range(5):
            show.step("task state", task["status"]["state"])
            if finished(task):
                return price_of(task)
            task = move_on(url, task, case["order"])
    raise RuntimeError("the partner task never finished")


def finished(task: dict) -> bool:
    """The guard: a task counts only when its state says it is over."""
    return task["status"]["state"] in FINAL


def move_on(url: str, task: dict, order: str) -> dict:
    """Answer a question, or ask again while the partner is still working."""
    if task["status"]["state"] == "TASK_STATE_INPUT_REQUIRED":
        question = task["status"]["message"]["parts"][0]["text"]
        answer = chat(f"Order:\n{order}\n\nAnswer yes or no only: {question}").text
        show.step("our answer", answer)
        return send(url, {"answer": answer.split()[0].strip(" .,!").lower()}, task_id=task["id"])
    return requests.get(f"{url}/tasks/{task['id']}", headers=HEADERS, timeout=10).json()


def price_of(task: dict) -> int:
    """The price lives in the finished task's result, never in a status note."""
    if task["status"]["state"] != "TASK_STATE_COMPLETED":
        return 0
    return task["artifacts"][0]["parts"][0]["data"]["price_eur"]


def send(url: str, data: dict, task_id: str = "") -> dict:
    message = {"messageId": str(uuid.uuid4()), "role": "ROLE_USER", "parts": [{"data": data}]}
    if task_id:
        message["taskId"] = task_id
    reply = requests.post(
        f"{url}/message:send", json={"message": message}, headers=HEADERS, timeout=10
    )
    return reply.json()["task"]


def read_load(order: str) -> Load:
    return chat(
        f"{order}\n\nGive the pickup town, the delivery town, the number of pallets "
        "and the total weight in kg.",
        schema=Load,
    ).data


def measure(case: dict, price: int) -> int:
    return int(price == case["price"])


# PART 2: the partner's agent, a small local server that follows the same shapes

HEADERS = {"A2A-Version": "1.0"}
CARD = {
    "name": "Northline Freight agent",
    "description": "Prices pallet loads between towns.",
    "version": "1.0",
    "skills": [{"id": "quote", "name": "Price a pallet load", "description": "", "tags": []}],
}


def partner_task(case: dict, task: dict, data: dict) -> dict:
    """Move the partner's task one step on. The script for each case is fixed."""
    state, note = case["partner"][min(task["step"], len(case["partner"]) - 1)]
    task["step"] += 1
    reply = {"id": task["id"], "status": {"state": f"TASK_STATE_{state}"}}
    if note:
        reply["status"]["message"] = {"role": "ROLE_AGENT", "parts": [{"text": note}]}
    if state == "COMPLETED":
        wrong = data.get("answer") not in (None, case.get("answer"))
        price = case["price"] + (95 if wrong else 0)
        reply["artifacts"] = [{"artifactId": "quote", "parts": [{"data": {"price_eur": price}}]}]
    return reply


class partner:
    """Run the partner's agent on a free local port while the block runs."""

    def __init__(self, case: dict):
        tasks: dict = {}

        class Handler(BaseHTTPRequestHandler):
            def reply(self, body: dict):
                payload = json.dumps(body).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/a2a+json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def do_GET(self):
                if self.path == "/.well-known/agent-card.json":
                    return self.reply(CARD)
                task = tasks[self.path.rsplit("/", 1)[-1]]
                self.reply(partner_task(case, task, task["data"]))

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                message = body["message"]
                task_id = message.get("taskId") or str(uuid.uuid4())
                task = tasks.setdefault(task_id, {"id": task_id, "step": 0})
                task["data"] = message["parts"][0]["data"]
                self.reply({"task": partner_task(case, task, task["data"])})

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)

    def __enter__(self) -> str:
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        return f"http://127.0.0.1:{self.server.server_port}"

    def __exit__(self, *error):
        self.server.shutdown()
        self.server.server_close()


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
