"""Keep memory in small files with an index, and open only the file you need."""

import re
import tempfile
from pathlib import Path

from agentic_patterns import show
from agentic_patterns.llm import chat, tool, tool_result

MEASURE = "questions answered right"
BETTER = "higher"
GUARD = "refuse_write"
BROKEN = "return None"

LIMIT = 700  # characters in one note. A note is read whole, so it stays small.

FILE = {"type": "string", "description": "a plain name such as garden.md"}
ABOUT = {"type": "string", "description": "one line saying what the file holds"}
TEXT = {"type": "string", "description": f"the notes. A file holds under {LIMIT} characters"}
READ = tool("read_file", "Read one memory file.", filename=FILE)


def writer(name: str, description: str) -> dict:
    return tool(name, description, filename=FILE, about=ABOUT, text=TEXT)


TOOLS = [READ,
    writer("add_notes", "Add facts to the end of a file, or start one. No need to read first."),
    writer("write_file", "Replace all of a file. Use only to change a fact, after reading it.")]


def naive(case: dict) -> dict[str, str]:
    """One note, rewritten after every talk and pasted into every question."""
    rules = (
        "You keep one note on a home renovation. Reply with the note only. "
        f"Keep it under {LIMIT} characters, which is about 100 words."
    )
    note = ""
    for message in case["sessions"]:
        prompt = (
            f"The note so far:\n{note or '(empty)'}\n\nToday the owner says:\n{message}\n\n"
            "Write the new note. Keep every decision and fact worth keeping, with exact "
            "codes, names and sizes. Replace facts that changed."
        )
        note = chat(prompt, system=rules).text
        for _ in range(3):
            if len(note) <= LIMIT:
                break
            note = chat(f"This note is too long. Shorten it:\n{note}", system=rules).text
        note = note[:LIMIT]
    show.step("the note after the last talk", f"{len(note)} characters")
    return {
        question: chat(f"Notes:\n{note}\n\n{question} {SHORT}").text
        for question, _ in case["questions"]
    }


def pattern(case: dict) -> dict[str, str]:
    """Many small files. Every talk starts fresh, with only the index."""
    folder = Path(tempfile.mkdtemp(prefix="memory-"))
    for message in case["sessions"]:
        session(
            folder,
            f"The owner says:\n{message}\n\nSave every decision and fact worth keeping. "
            "Use one file per room or topic, such as kitchen.md or money.md, not one big file. "
            "Keep exact codes, names and sizes. If something changed, replace the old fact.",
            TOOLS,
        )
    show.step("the index after the last talk", index(folder))
    return {q: session(folder, f"{q} {SHORT}", [READ]) for q, _ in case["questions"]}


def session(folder: Path, task: str, tools: list) -> str:
    """One fresh talk. The model opens and writes files with tools."""
    system = (
        "You track a home renovation. You remember nothing between talks. "
        "Make all the tool calls you can in one turn. "
        f"Your memory is these files:\n{index(folder) or '(no files yet)'}"
    )
    messages = [{"role": "user", "content": task}]
    read: set[str] = set()
    for _ in range(12):
        reply = chat(messages=messages, system=system, tools=tools)
        if not reply.tool_calls:
            return reply.text
        messages.append(reply.message)
        for request in reply.tool_calls:
            messages.append(tool_result(request, use(folder, request, read)))
    raise RuntimeError("the model kept using tools and never finished")


def use(folder: Path, request, read: set[str]) -> str:
    name = request.args.get("filename", "")
    path = folder / name
    if request.name == "read_file":
        if not plain_name(name) or not path.exists():
            return "no such file"
        read.add(name)
        return path.read_text()
    about, text = " ".join(request.args["about"].split()), request.args["text"]
    seen = read
    if request.name == "add_notes" and plain_name(name) and path.exists():
        # Adding keeps every old line, so nothing unread can be lost.
        about, old = path.read_text().split("\n", 1)
        text, seen = f"{old}\n{text}", read | {name}
    refused = refuse_write(folder, name, text, seen)
    if refused:
        show.step("write refused", f"{name}: {refused}")
        return f"Not saved: {refused}"
    if request.name == "write_file" or not path.exists():
        read.add(name)  # it wrote all of the file, so it knows what is there
    path.write_text(f"{about}\n{text}")
    return "saved"


def refuse_write(folder: Path, name: str, text: str, read: set[str]) -> str | None:
    """The guard: stay in the folder, stay small, and never overwrite unread notes."""
    if not plain_name(name):
        return "use a plain name such as garden.md"
    if len(text) > LIMIT:
        return f"over {LIMIT} characters. Tidy it, or move one topic to its own file."
    if (folder / name).exists() and name not in read:
        return "this file exists. Read it first, so you keep what it holds."
    return None


def measure(case: dict, answers: dict[str, str]) -> int:
    """An answer is right when it holds the true value, and not as part of a longer number."""

    def plain(value: str) -> str:
        return re.sub(r"[^a-z0-9 ]", "", value.lower())

    return sum(
        bool(re.search(rf"(?<!\d){plain(truth)}(?!\d)", plain(answers[question])))
        for question, truth in case["questions"]
    )


# PART 2: weeks of talks about two renovations, then questions

def plain_name(name: str) -> bool:
    return bool(re.fullmatch(r"[a-z0-9_-]+\.md", name))


def index(folder: Path) -> str:
    """Built from the first line of each file, so it can never drift from them."""
    files = sorted(folder.glob("*.md"))
    return "\n".join(f"{path.name}: {path.read_text().splitlines()[0]}" for path in files)


SHORT = "Answer with the value only. Say unknown if you do not know."

COTTAGE = [
    "Kitchen first. Cabinets are sage green, code SG14. Worktop is oak, 38mm thick. "
    "Fitter is Dev Rana, he starts 7 April. The sink is a white ceramic one, 80cm wide.",
    "Bathroom plan: walk-in shower 1200 by 800, wall tiles are Harbour Blue, floor tiles "
    "are slate. Plumber is Ines Costa. Towel rail goes left of the door, brass finish.",
    "Money: the total budget is 28500 pounds. We hold back 2500 as a spare. Dev's deposit "
    "was 1800. The bank loan is 12000 over five years.",
    "Bedrooms: main bedroom paint is Clay Pink, small room is Mist Grey. Carpet is wool "
    "from Hartley's, order number HC2281. Wardrobes are 240cm high.",
    "Electrics: electrician is Sam Okafor. We want 6 double sockets in the kitchen, "
    "the fuse box moves to the porch, and downstairs lights are warm white 2700K.",
    "Windows: eight new ones from Larkfield, quote 6400 pounds, delivery week of 19 May. "
    "Front door is painted navy. Back door stays as it is.",
    "Change: the worktop is now quartz, not oak, because of water marks. Also the skip "
    "company is Binfield, collection every second Friday.",
    "Garden: patio is sandstone, 18 square metres. Fence is 1.8m on the north side. "
    "Landscaper Jo Marsh can start in July. The shed gets a green roof.",
    "Change: the plumber is now Omar Haddad, Ines is moving away. The shower stays the same "
    "size. Boiler service is booked with him too.",
    "Utility room: washer space is 62cm, the shelf is beech, the tap is on the left wall. "
    "Tumble dryer vents through the north wall. Flooring is vinyl, pattern code VN208.",
    "Heating: boiler is a Corran 28, nine radiators, the hall one is cream. Thermostat goes "
    "by the stairs. Heating engineer is Pete Lowe, he visits 11 June.",
    "Office: desk wall is Teal, two shelves 90cm long, blind is bamboo. Internet socket "
    "sits under the window. Chair is already ordered, reference CH5530.",
    "Roof: roofer is Bram Visser, 14 slates to replace, gutters in black. Scaffold hire "
    "is 740 pounds and goes up on 2 May. Chimney pot gets a cowl.",
    "Stairs: runner is striped, 65cm wide, from Pennant Mills. Handrail stays oak. Newel "
    "cap is a ball shape. The third step creaks, joiner Ana Ruiz will fix it.",
    "Insurance and permits: insurer is Fairway, policy FW90412. Building control fee was "
    "260 pounds. Inspector comes 23 June. Keep every receipt in the blue box.",
]
FLAT = [
    "Starting on the living room. Floor is engineered walnut from Colby, 34 square metres. "
    "Walls are Chalk White. The radiator becomes a tall anthracite one, 1600mm.",
    "Kitchen: units are matt black, handles are brass, worktop is terrazzo. Fitter is "
    "Rhea Patel, starting 3 June. Fridge space must be 70cm wide.",
    "Money: the budget cap is 19750 pounds. Rhea took a deposit of 950. We keep 1500 "
    "aside for surprises. The council permit cost 310.",
    "Bathroom: bath is a 1600 straight one, tiles are Sea Foam, tap finish is chrome. "
    "Tiler is Luis Ferreira. Mirror cabinet is 90cm.",
    "Building manager is Mrs Quinlan. Noisy work only 9 to 4 on weekdays. Lift must be "
    "booked two days ahead. Parking bay number 27 is ours for deliveries.",
    "Study: shelves are birch plywood, desk is 180cm long, paint is Olive. We want 4 "
    "network points and the router lives in the hall cupboard.",
    "Change: the worktop is now black granite, terrazzo was too dear. Waste removal is "
    "booked with Kerbside Co every Monday.",
    "Lighting: electrician is Tom Becker. Pendant over the table is rattan, bedroom lights "
    "dim, hall has a motion sensor. Certificate due 28 June.",
    "Change: the tiler is now Anya Sokol, Luis hurt his back. Same tiles. She can only "
    "work in the second week of June.",
    "Balcony: decking is composite in charcoal, 7 square metres, two planters 60cm long. "
    "The awning is striped, from Sunline, order SL4471.",
    "Hall: coat cupboard is 55cm deep, mirror is round, floor mat well is 90 by 60. The "
    "doorbell is a brass push and the intercom code is 4482.",
    "Second bedroom: paint is Apricot, bed is 135cm, blackout curtains from Weller's. "
    "Wardrobe fitter is Ian Moss, visiting 18 June.",
    "Windows: glazier is Petra Kuhn, three panes to replace, trickle vents white. Her "
    "quote is 1240 pounds and the lead time is five weeks.",
    "Insurance and handover: insurer is Northgate, policy NG77120. Final clean is booked "
    "with Brightway on 4 July. Spare keys go to Mrs Quinlan.",
    "Smart home: thermostat is in the hall, two smoke alarms and one carbon monoxide "
    "alarm by the boiler. Door sensor battery type is CR2032.",
]

CASES = [
    {
        "sessions": COTTAGE,
        "questions": [
            ("What is the cabinet colour code?", "SG14"),
            ("How wide is the kitchen sink, in cm?", "80"),
            ("What colour or name are the bathroom wall tiles?", "harbour blue"),
            ("How much was the fitter's deposit, in pounds?", "1800"),
            ("What is the carpet order number?", "HC2281"),
            ("What is the worktop made of now?", "quartz"),
            ("What is the name of the plumber now?", "omar"),
            ("What colour is the front door?", "navy"),
            ("How many double sockets go in the kitchen? Use digits.", "6"),
            ("What is the vinyl pattern code?", "VN208"),
            ("What date does the heating engineer visit?", "11 june"),
            ("What is the office chair order reference?", "CH5530"),
            ("How much is the scaffold hire, in pounds?", "740"),
            ("How wide is the stair runner, in cm?", "65"),
            ("What is the insurance policy number?", "FW90412"),
        ],
    },
    {
        "sessions": FLAT,
        "questions": [
            ("How many square metres of walnut floor?", "34"),
            ("How wide must the fridge space be, in cm?", "70"),
            ("What did the council permit cost, in pounds?", "310"),
            ("How wide is the mirror cabinet, in cm?", "90"),
            ("What is our parking bay number?", "27"),
            ("What is the worktop made of now?", "granite"),
            ("What is the name of the tiler now?", "anya"),
            ("What wood or material are the study shelves?", "birch"),
            ("When is the kitchen fitter starting?", "3 june"),
            ("What is the awning order number?", "SL4471"),
            ("What is the intercom code?", "4482"),
            ("What is the paint in the second bedroom?", "apricot"),
            ("How much is the glazier's quote, in pounds?", "1240"),
            ("What is the insurance policy number?", "NG77120"),
            ("What battery type does the door sensor use?", "CR2032"),
        ],
    },
]
