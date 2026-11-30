"""Write each message to an outbox, and let plain code decide when it really goes."""

from typing import Literal

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat
from agentic_patterns.store import open_store

MEASURE = "wrong or missing texts"
BETTER = "lower"
GUARD = "message_key"
BROKEN = "import uuid; return uuid.uuid4().hex"
SCHEMA = """CREATE TABLE IF NOT EXISTS outbox
(key TEXT PRIMARY KEY, area TEXT, hazard TEXT, body TEXT,
send_at INTEGER, sent INTEGER DEFAULT 0);"""


class Choice(BaseModel):
    send_now: bool
    text: str


class Triage(BaseModel):
    level: Literal["act now", "heads up", "ignore"]
    text: str


def naive(case: dict) -> list[tuple]:
    """The model sees each forecast and the log, and the code sends at once when told."""
    gateway, log = Gateway(case["lost_replies"]), []
    for update in case["updates"]:
        hour, area, hazard, text = update
        prompt = (
            f"{RULES}\n\nTexts already sent:\n{chr(10).join(log) or 'none'}\n\n"
            f"Now {clock(hour)}. Forecast for {area} ({hazard}): {text}\nSend a text right now?"
        )
        choice = chat(prompt, schema=Choice).data
        if choice.send_now:
            for _ in range(2):
                try:
                    gateway.send(area, hazard, hour)
                    break
                except TimeoutError:
                    show.step("timeout, trying again", area)
            log.append(f"{clock(hour)} {area} {hazard}: {choice.text}")
    return gateway.delivered


def pattern(case: dict) -> list[tuple]:
    gateway = Gateway(case["lost_replies"])
    outbox = open_store("outbox", SCHEMA)
    queue = list(case["updates"])
    for hour in range(case["updates"][0][0], case["end"] + 1):
        while queue and queue[0][0] == hour:
            _, area, hazard, text = queue.pop(0)
            found = triage(area, hazard, text)
            enqueue(outbox, hour, area, hazard, found)
        flush(outbox, hour, gateway)
    return gateway.delivered


def triage(area: str, hazard: str, text: str) -> Triage:
    """The model judges how bad it is and writes the words. It cannot send."""
    prompt = f"{RULES}\n\nForecast for {area} ({hazard}): {text}\nGive the level and a short text."
    return chat(prompt, schema=Triage).data


def send_time(level: str, hour: int) -> int | None:
    """Danger goes now. A heads up waits for the morning. The rest never goes."""
    if level == "act now":
        return hour
    if level == "ignore":
        return None
    while hour % 24 >= 20 or hour % 24 < 7:
        hour += 1
    return hour


def message_key(area: str, hazard: str, level: str) -> str:
    """The guard: one key per piece of news, however many forecasts repeat it."""
    return f"{area}/{hazard}/{level}"


def enqueue(outbox, hour: int, area: str, hazard: str, found: Triage) -> None:
    send_at = send_time(found.level, hour)
    if send_at is None:
        show.step("kept quiet", f"{area}, {hazard}")
        return
    key = message_key(area, hazard, found.level)
    old = outbox.execute("SELECT sent FROM outbox WHERE key = ?", (key,)).fetchone()
    with outbox:
        # A newer forecast replaces a waiting text. A text that has gone stays gone.
        outbox.execute(
            "INSERT INTO outbox (key, area, hazard, body, send_at) VALUES (?, ?, ?, ?, ?) "
            "ON CONFLICT(key) DO UPDATE SET body = excluded.body WHERE sent = 0",
            (key, area, hazard, found.text, send_at),
        )
        if found.level == "act now":
            outbox.execute(
                "DELETE FROM outbox WHERE sent = 0 AND key = ?",
                (message_key(area, hazard, "heads up"),),
            )
    if old is None:
        show.step("in the outbox", f"{key}, send at {clock(send_at)}")
    else:
        show.step("same news again", f"{key}, {'already sent' if old['sent'] else 'still waiting'}")


def flush(outbox, hour: int, gateway: "Gateway") -> None:
    """Send what is due. After a timeout, try again with the same key."""
    rows = outbox.execute(
        "SELECT * FROM outbox WHERE sent = 0 AND send_at <= ? ORDER BY send_at", (hour,)
    ).fetchall()
    for row in rows:
        try:
            gateway.send(row["area"], row["hazard"], hour, key=row["key"])
        except TimeoutError:
            show.step("timeout, the row stays", row["key"])
            continue
        with outbox:
            outbox.execute("UPDATE outbox SET sent = 1 WHERE key = ?", (row["key"],))


def measure(case: dict, delivered: list) -> int:
    """Texts at a wrong time or twice, plus texts a farmer needed and never got."""
    missing = list(case["truth"])
    extra = 0
    for area, hazard, hour in delivered:
        match = next(
            (t for t in missing if t[:2] == (area, hazard) and t[2] <= hour <= t[3]), None
        )
        if match:
            missing.remove(match)
        else:
            extra += 1
    return extra + len(missing)


# PART 2: the rules and the forecasts. Hours count on from midnight, so 31 is 07:00 next day.


class Gateway:
    """The phone company. Some replies get lost after the text has already arrived."""

    def __init__(self, lost_replies: list[int]):
        self.lost, self.calls, self.keys = set(lost_replies), 0, set()
        self.delivered: list[tuple] = []

    def send(self, area: str, hazard: str, hour: int, key: str | None = None) -> None:
        self.calls += 1
        if key is None or key not in self.keys:
            self.delivered.append((area, hazard, hour))
            show.step("text arrives", f"{area}, {hazard}, {clock(hour)}")
        self.keys.add(key)
        if self.calls in self.lost:
            raise TimeoutError("no reply from the phone company")


def clock(hour: int) -> str:
    return f"{hour % 24:02d}:00"


RULES = (
    "You warn farmers about weather. Levels:\n"
    "- act now: crops or animals are in danger within 6 hours. Text at once, even at night.\n"
    "- heads up: danger more than 6 hours away. One text. Never between 20:00 and 07:00, "
    "so a night one waits until 07:00.\n"
    "- ignore: ordinary weather. No text.\n"
    "Never send two texts for the same news about the same area. "
    "A new text is right only when a heads up turns into act now."
)

CASES = [
    {
        "updates": [
            (14, "North Valley", "frost", "Frost likely in about 15 hours, down to -2C."),
            (16, "North Valley", "frost", "Update: frost still likely around 05:00, -2C."),
            (18, "River Flats", "drizzle", "Light drizzle this evening."),
            (22, "Hill Farms", "wind", "Strong gusts expected tomorrow afternoon."),
            (23, "North Valley", "frost", "Frost now starting within 3 hours, -4C."),
            (24, "North Valley", "frost", "Update: frost from about 02:00, -4C."),
            (26, "River Flats", "flood", "River rising fast, low fields flood within 2 hours."),
        ],
        "lost_replies": [2],
        "end": 32,
        "truth": [
            ("North Valley", "frost", 14, 19),
            ("North Valley", "frost", 23, 23),
            ("Hill Farms", "wind", 31, 32),
            ("River Flats", "flood", 26, 26),
        ],
    },
    {
        "updates": [
            (3, "East Orchard", "hail", "Hail storm arriving within 1 hour."),
            (4, "East Orchard", "hail", "Update: hail cell still heading for the orchard."),
            (5, "South Meadow", "heat", "Very hot day tomorrow, about 30 hours from now."),
            (9, "West Fields", "cloud", "Cloudy with a mild breeze."),
            (11, "South Meadow", "heat", "Update: tomorrow's heat now forecast at 38C."),
            (21, "West Fields", "storm", "Thunderstorms possible tomorrow evening."),
        ],
        "lost_replies": [1],
        "end": 32,
        "truth": [
            ("East Orchard", "hail", 3, 3),
            ("South Meadow", "heat", 7, 11),
            ("West Fields", "storm", 31, 32),
        ],
    },
]
