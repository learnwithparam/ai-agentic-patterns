"""Let experts post findings on a shared board and react to each other's posts."""

from typing import Literal

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "parts labelled correctly"
BETTER = "higher"
GUARD = "accept"
BROKEN = "board.extend(posts)\n    return posts"
ROUNDS = 3


class Finding(BaseModel):
    part: str
    status: Literal["broken", "symptom", "fine"]
    evidence: str


class Report(BaseModel):
    findings: list[Finding]


def naive(case: dict) -> dict:
    """Ask each expert once about their own logs, then merge the answers."""
    labels = {}
    for expert, logs in case["experts"].items():
        report = ask_expert(expert, logs, board=[])
        for finding in report.findings:
            labels[finding.part] = finding.status
    return labels


def pattern(case: dict) -> dict:
    board: list[Finding] = []
    for number in range(1, ROUNDS + 1):
        changed = False
        for expert, logs in case["experts"].items():
            posts = ask_expert(expert, logs, board).findings
            new = accept(board, posts, logs)
            changed = changed or bool(new)
            for finding in new:
                show.step(f"round {number}, {expert} posts", f"{finding.part}: {finding.status}")
        if not changed:
            show.step("the board is quiet, stop")
            break
    return {finding.part: finding.status for finding in board}


def ask_expert(expert: str, logs: str, board: list[Finding]) -> Report:
    shared = "\n".join(f"- {f.part}: {f.status}. {f.evidence}" for f in board)
    others = f"\n\nFindings on the shared board so far:\n{shared}" if board else ""
    return chat(
        f"You are the {expert} expert for a greenhouse. {STATUS_RULES}\n\n"
        f"Your logs:\n{logs}{others}\n\nReport each of your own parts. In evidence, copy the "
        "start of one log line, from its time to the next comma.",
        schema=Report,
    ).data


def accept(board: list[Finding], posts: list[Finding], logs: str) -> list[Finding]:
    """The guard: a post must point at a real log line and must change something."""
    times = {line.split()[0] for line in logs.strip().split("\n")}
    new = []
    for post in posts:
        old = next((f for f in board if f.part == post.part), None)
        backed = any(time in post.evidence for time in times)
        if not backed or (old and old.status == post.status):
            continue
        if old:
            board.remove(old)
        board.append(post)
        new.append(post)
    return new


def measure(case: dict, labels: dict) -> int:
    """How many parts have the true status."""
    return sum(labels.get(part) == status for part, status in case["truth"].items())


# PART 2: the greenhouse logs

STATUS_RULES = (
    "Give each part one status. 'broken' means the part itself has failed. 'symptom' means the "
    "part acts oddly only because something else failed. 'fine' means it behaves normally. "
    "Part names are the words before each colon in the logs."
)

CASES = [
    {
        "experts": {
            "water": "11:20 pump: running 3 times longer than usual, motor current normal\n"
            "11:35 drip line: pressure normal, no leak found\n"
            "12:05 soil probe: very dry in every bed",
            "climate": "10:55 roof vent: told to open, position stayed at 0 percent\n"
            "11:10 air sensor: 41 degrees, matches the hand thermometer\n"
            "11:15 fan: running at full speed, spins freely",
            "power": "09:00 mains: steady all day\n"
            "10:55 vent motor: drew no current when told to open\n"
            "11:30 backup battery: full",
        },
        "truth": {
            "pump": "symptom",
            "drip line": "fine",
            "soil probe": "symptom",
            "roof vent": "symptom",
            "air sensor": "symptom",
            "fan": "symptom",
            "mains": "fine",
            "vent motor": "broken",
            "backup battery": "fine",
        },
    },
    {
        "experts": {
            "climate": "03:00 heater: switched on and off 40 times in one hour\n"
            "03:10 air sensor: jumps between 4 and 30 degrees, hand thermometer stays at 12\n"
            "03:30 roof vent: opens and closes with each jump",
            "water": "04:00 mist nozzle: sprayed 12 times last night, usual is none\n"
            "05:00 water tank: nearly empty\n"
            "06:00 pump: normal current, ran only when the nozzle was told to spray",
            "power": "02:55 sensor cable: connector found wet and green with rust\n"
            "03:05 mains: steady all night\n"
            "03:15 fuse box: no trips",
        },
        "truth": {
            "heater": "symptom",
            "air sensor": "symptom",
            "roof vent": "symptom",
            "mist nozzle": "symptom",
            "water tank": "symptom",
            "pump": "fine",
            "sensor cable": "broken",
            "mains": "fine",
            "fuse box": "fine",
        },
    },
]
