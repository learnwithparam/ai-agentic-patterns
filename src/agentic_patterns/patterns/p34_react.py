"""Think, look something up, read it, and only then decide what to look up next."""

from agentic_patterns import show
from agentic_patterns.llm import chat, tool, tool_result

MEASURE = "deliveries traced to the right place"
BETTER = "higher"
GUARD = "observe"
BROKEN = "return records.get(record_id, 'no such record')"
NO_WIN = "both versions traced every parcel, so the page says it did not win"
STEPS = 10


def naive(case: dict) -> str:
    """Act only: the same tool and step limit, with no reasons and no nudge."""
    record = case["records"][case["start"]]
    messages = [{"role": "user", "content": f"{question(case)}\nFirst record: {record}"}]
    for _ in range(STEPS):
        reply = chat(messages=messages, tools=TOOLS)
        if not reply.tool_calls:
            return reply.text
        messages.append(reply.message)
        for call in reply.tool_calls:
            found = case["records"].get(call.args["record_id"], "no such record")
            messages.append(tool_result(call, found))
    return "no answer within the step limit"


def pattern(case: dict) -> str:
    """The loop: each result is read before the next lookup is chosen."""
    record = case["records"][case["start"]]
    ask = f"{question(case)}\nFirst record: {record}\nBefore each lookup, say in one line why."
    messages = [{"role": "user", "content": ask}]
    seen: set[str] = set()
    for _ in range(STEPS):
        reply = chat(messages=messages, tools=TOOLS)
        if reply.text and reply.tool_calls:
            show.step("thought", reply.text)
        if not reply.tool_calls:
            return reply.text
        messages.append(reply.message)
        for call in reply.tool_calls:
            result = observe(case["records"], call.args["record_id"], seen)
            show.step(f"look up {call.args['record_id']}", result)
            messages.append(tool_result(call, result))
    return "no answer within the step limit"


def observe(records: dict, record_id: str, seen: set) -> str:
    """The guard: asking for the same record twice gets a nudge, so the loop moves on."""
    if record_id in seen:
        return "You already read this record. Use what it said, or look somewhere new."
    seen.add(record_id)
    return records.get(record_id, "no such record")


def question(case: dict) -> str:
    return (
        f"A pharmacy delivery for {case['start']} never reached the patient. Find where "
        "the parcel physically is right now. Records point to other records by their id. "
        "Finish with one line: ANSWER: <the place id>"
    )


def measure(case: dict, answer: str) -> int:
    """The answer line must name the place where the parcel really is."""
    last = answer.rsplit("ANSWER:", 1)[-1] if "ANSWER:" in answer else ""
    return int(case["place"].lower() in last.lower())


# PART 2: the records of three lost parcels

TOOLS = [tool("lookup", "Read one record by its id.", record_id={"type": "string"})]

CASES = [
    {
        "start": "ORD-311",
        "place": "LOCKER-8",
        "records": {
            "ORD-311": "Patient Mrs Ahn. Packed and given to run RUN-52.",
            "RUN-52": "Driver log is LOG-D7. Planned stops: 14.",
            "LOG-D7": "Van broke down after stop 9. Remaining parcels moved, see swap SWP-4.",
            "SWP-4": "Parcels moved to driver of run RUN-60.",
            "RUN-60": "Driver log is LOG-D2.",
            "LOG-D2": "Mrs Ahn not home. Parcel left per card CARD-118.",
            "CARD-118": "Deposited in LOCKER-8. Code sent to an old phone number.",
        },
    },
    {
        "start": "ORD-507",
        "place": "DEPOT-COLD",
        "records": {
            "ORD-507": "Insulin for Mr Diaz. Handed to run RUN-19.",
            "RUN-19": "Driver log is LOG-D4.",
            "LOG-D4": "Cold box alarm at stop 3. Followed procedure PROC-C.",
            "PROC-C": "Cold items with an alarm are returned. See return note for that run, "
                      "RET-19.",
            "RET-19": "Box checked in at the gate, then moved, see shelf scan SCN-88.",
            "SCN-88": "Scanned into DEPOT-COLD, waiting for a pharmacist to check it.",
        },
    },
    {
        "start": "ORD-902",
        "place": "FLAT-12",
        "records": {
            "ORD-902": "Ms Bruno, Flat 21. Run RUN-33.",
            "RUN-33": "Driver log is LOG-D9.",
            "LOG-D9": "Marked delivered. Photo reference PH-440.",
            "PH-440": "Photo shows a door with number plate 12. See neighbour report NB-7.",
            "NB-7": "The tenant of FLAT-12 has the bag and has not opened it.",
        },
    },
]
