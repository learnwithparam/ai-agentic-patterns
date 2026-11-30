"""Store every event before you answer for it, then work through the inbox in small runs."""

import tempfile
from pathlib import Path
from typing import Literal

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat
from agentic_patterns.store import open_store

MEASURE = "wrong or missing messages"
BETTER = "lower"
GUARD = "dedupe_key"
BROKEN = "import uuid; return uuid.uuid4().hex"
BATCH = 6
SCHEMA = """CREATE TABLE IF NOT EXISTS inbox
(key TEXT PRIMARY KEY, unit TEXT, line TEXT, done INTEGER DEFAULT 0);"""


class Decision(BaseModel):
    action: Literal["nothing", "text the tenant", "call the manager"]


def decide(lines: list[str]) -> str:
    prompt = f"{RULES}\n\nAlerts for one unit:\n" + "\n".join(lines)
    return chat(prompt, schema=Decision).data.action


def line_of(alert: dict) -> str:
    return f"{alert['time']} unit {alert['unit']}: {alert['text']}"


def naive(case: dict) -> list[tuple]:
    """Say yes to each alert, keep it in a list, and ask the model about each one."""
    sent: list[tuple] = []
    queue = list(case["alerts"])
    for position, alert in enumerate(queue):
        if position == case["crash_after"]:
            show.step("the server restarts", f"{len(queue) - position} alerts only in memory")
            break
        handle_now(alert, sent)
    for alert in case["later"]:
        handle_now(alert, sent)
    return sent


def handle_now(alert: dict, sent: list) -> None:
    act(alert["unit"], decide([line_of(alert)]), sent)


def pattern(case: dict) -> list[tuple]:
    folder = Path(tempfile.mkdtemp(prefix="inbox-"))
    sent: list[tuple] = []
    inbox = open_store("inbox", SCHEMA, folder)
    for alert in case["alerts"]:
        accept(inbox, alert)
    work(inbox, sent, runs=case["crash_after"])
    inbox.close()
    show.step("the server restarts", "the inbox is a file, so nothing is lost")
    inbox = open_store("inbox", SCHEMA, folder)
    for alert in case["later"]:
        accept(inbox, alert)
    work(inbox, sent)
    return sent


def accept(inbox, alert: dict) -> None:
    """Save the alert first. Only then tell the sensor that we have it."""
    with inbox:
        added = inbox.execute(
            "INSERT OR IGNORE INTO inbox (key, unit, line) VALUES (?, ?, ?)",
            (dedupe_key(alert), alert["unit"], line_of(alert)),
        ).rowcount
    if not added:
        show.step("sent twice, kept once", line_of(alert))


def dedupe_key(alert: dict) -> str:
    """The guard: the sensor reuses its id when it sends an alert again."""
    return alert["id"]


def work(inbox, sent: list, runs: int | None = None) -> None:
    """Each run takes one unit, at most BATCH alerts. `runs` stops early, like a crash."""
    done = 0
    while done != runs and (batch := next_batch(inbox)):
        show.step(f"run {done + 1}", [row["line"] for row in batch])
        act(batch[0]["unit"], decide([row["line"] for row in batch]), sent)
        with inbox:
            inbox.executemany(
                "UPDATE inbox SET done = 1 WHERE key = ?", [(row["key"],) for row in batch]
            )
        done += 1


def next_batch(inbox) -> list:
    return inbox.execute(
        "SELECT * FROM inbox WHERE done = 0 AND unit = "
        "(SELECT unit FROM inbox WHERE done = 0 ORDER BY rowid LIMIT 1) "
        "ORDER BY rowid LIMIT ?",
        (BATCH,),
    ).fetchall()


def act(unit: str, action: str, sent: list) -> None:
    if action != "nothing":
        show.step("sent", f"{action} about {unit}")
        sent.append((unit, action))


def measure(case: dict, sent: list) -> int:
    """Messages that should not have gone out, plus messages that never did."""
    missing = list(case["truth"])
    extra = 0
    for message in sent:
        if message in missing:
            missing.remove(message)
        else:
            extra += 1
    return extra + len(missing)


# PART 2: the site rules and the nights of alerts

RULES = (
    "You watch the doors of a storage site. Pick one action for the unit.\n"
    "- Door opened and no good code within two minutes: call the manager.\n"
    "- Door opened with a good code within two minutes, then shut: nothing.\n"
    "- Good code, but the door is still open after ten minutes: text the tenant.\n"
    "- Anything else, such as a low battery: nothing."
)


def alert(number: str, time: str, unit: str, text: str) -> dict:
    return {"id": number, "time": time, "unit": unit, "text": text}


OPEN, CODE_OK, SHUT = "door opened", "good code entered", "door shut"
LEFT_OPEN = "door still open after 12 minutes"
FORCED = "no code entered 3 minutes after the door opened"

CASES = [
    {
        "alerts": [
            alert("a1", "21:02", "B14", OPEN),
            alert("a2", "21:02", "B14", CODE_OK),
            alert("a3", "21:09", "B14", SHUT),
            alert("a4", "21:15", "C02", OPEN),
            alert("a5", "21:15", "C02", CODE_OK),
            alert("a6", "21:27", "C02", LEFT_OPEN),
            alert("a6", "21:27", "C02", LEFT_OPEN),
            alert("a7", "21:40", "D07", OPEN),
            alert("a8", "21:43", "D07", FORCED),
        ],
        "later": [
            alert("a9", "22:05", "E11", "sensor battery low"),
            alert("a8", "21:43", "D07", FORCED),
        ],
        "crash_after": 1,
        "truth": [("C02", "text the tenant"), ("D07", "call the manager")],
    },
    {
        "alerts": [
            alert("b1", "02:10", "A03", OPEN),
            alert("b2", "02:13", "A03", FORCED),
            alert("b2", "02:13", "A03", FORCED),
            alert("b3", "06:30", "F20", OPEN),
            alert("b4", "06:31", "F20", CODE_OK),
            alert("b5", "06:36", "F20", SHUT),
            alert("b6", "07:00", "G08", OPEN),
            alert("b7", "07:01", "G08", CODE_OK),
            alert("b8", "07:13", "G08", LEFT_OPEN),
        ],
        "later": [alert("b2", "02:13", "A03", FORCED)],
        "crash_after": 2,
        "truth": [("A03", "call the manager"), ("G08", "text the tenant")],
    },
]
