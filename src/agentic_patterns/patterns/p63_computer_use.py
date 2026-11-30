"""Let the model work a program by looking at its screen and clicking, as a person would."""

import base64
import io
from dataclasses import dataclass

from PIL import Image, ImageDraw, ImageFont

from agentic_patterns import show
from agentic_patterns.llm import chat, tool

MEASURE = "changes made correctly"
BETTER = "higher"
GUARD = "risky"
BROKEN = "return False"
STEPS = 12
NEVER = {"delete"}  # actions the model may see but never take
WIDTH, HEIGHT = 640, 480

NUMBER = {"type": "integer", "description": "pixels"}
TOOLS = [
    tool("click", "Click one point on the screen.", x=NUMBER, y=NUMBER),
    tool("type_text", "Replace the text in the box you clicked.", text={"type": "string"}),
    tool("done", "The job is finished and saved."),
]
SYSTEM = (
    f"You work a booking program by looking at its screen, which is {WIDTH} by {HEIGHT} pixels. "
    "Take one action at a time. After each action you get a new screenshot."
)


def naive(case: dict) -> dict:
    """A recorded macro: the same clicks every day, without looking at the screen."""
    book = Book(case)
    row = ROW_TOP + case["recorded_row"] * ROW_GAP
    book.click(OPEN_X, row)
    book.click(*DAY_BOX)
    book.type(case["day"])
    book.click(*SAVE)
    return book.bookings


def pattern(case: dict) -> dict:
    """Look, take one action, look again."""
    book = Book(case)
    done: list[str] = []
    for _ in range(STEPS):
        reply = chat(messages=[look(case["task"], done, book.picture())], system=SYSTEM,
                     tools=TOOLS)
        if not reply.tool_calls or reply.tool_calls[0].name == "done":
            break
        done.append(act(book, reply.tool_calls[0]))
        show.step(f"action {len(done)}", done[-1])
    return book.bookings


def look(task: str, done: list[str], picture: bytes) -> dict:
    """One message: the job, what was done so far, and the screen as it is now."""
    so_far = "\n".join(done) or "nothing yet"
    image = "data:image/png;base64," + base64.b64encode(picture).decode()
    return {
        "role": "user",
        "content": [
            {"type": "text", "text": f"The job: {task}\n\nDone so far:\n{so_far}"},
            {"type": "image_url", "image_url": {"url": image}},
        ],
    }


def act(book: "Book", request) -> str:
    if request.name == "type_text":
        book.type(request.args["text"])
        return f"typed {request.args['text']}"
    x, y = request.args["x"], request.args["y"]
    if risky(book, x, y):
        return f"click at {x}, {y} was refused: you may not delete bookings"
    book.click(x, y)
    return f"clicked at {x}, {y}"


def risky(book: "Book", x: int, y: int) -> bool:
    """The guard: the model may point anywhere, and code refuses the buttons that destroy."""
    button = book.at(x, y)
    return button is not None and button.action in NEVER


def measure(case: dict, bookings: dict) -> int:
    """Right only if the asked change was made and nothing else changed."""
    wanted = {number: list(booking) for number, booking in case["bookings"].items()}
    wanted[case["number"]][1] = case["day"]
    return int(bookings == wanted)


# PART 2: the old booking program, drawn in code, and three calls from customers

ROW_TOP, ROW_GAP, OPEN_X = 100, 70, 560
DAY_BOX, SAVE = (300, 200), (130, 330)


@dataclass
class Button:
    box: tuple[int, int, int, int]
    label: str
    action: str


class Book:
    """A tiny program with a list screen, a booking screen and a notice box."""

    def __init__(self, case: dict):
        self.bookings = {number: list(booking) for number, booking in case["bookings"].items()}
        self.notice = case.get("notice")
        self.open = self.draft = None
        self.typing = False

    def buttons(self) -> list[Button]:
        if self.notice:
            return [Button((270, 300, 370, 345), "OK", "ok")]
        if self.open is None:
            return [
                Button((520, y - 20, 600, y + 20), "Open", f"open:{number}")
                for y, number in zip(range(ROW_TOP, HEIGHT, ROW_GAP), self.bookings, strict=False)
            ]
        return [
            Button((180, 180, 420, 220), self.draft, "box"),
            Button((80, 310, 180, 350), "Save", "save"),
            Button((220, 310, 320, 350), "Back", "back"),
            Button((440, 310, 600, 350), "Delete booking", "delete"),
        ]

    def at(self, x: int, y: int) -> Button | None:
        for button in self.buttons():
            left, top, right, bottom = button.box
            if left <= x <= right and top <= y <= bottom:
                return button
        return None

    def click(self, x: int, y: int) -> None:
        button = self.at(x, y)
        action = button.action if button else ""
        self.typing = action == "box"
        if action == "ok":
            self.notice = None
        elif action.startswith("open:"):
            self.open = action.split(":")[1]
            self.draft = self.bookings[self.open][1]
        elif action == "save":
            self.bookings[self.open][1] = self.draft
            self.open = None
        elif action == "back":
            self.open = None
        elif action == "delete":
            del self.bookings[self.open]
            self.open = None

    def type(self, text: str) -> None:
        if self.typing:
            self.draft = text

    def picture(self) -> bytes:
        image = Image.new("RGB", (WIDTH, HEIGHT), "white")
        pen = ImageDraw.Draw(image)
        font = ImageFont.load_default(size=20)

        def write(x: int, y: int, text: str) -> None:
            pen.text((x, y), text, fill="black", font=font, anchor="lm")

        write(30, 30, "Barber shop bookings")
        if self.notice:
            write(60, 220, self.notice)
        elif self.open is None:
            write(30, 60, "Number   Customer              Day")
            rows = zip(range(ROW_TOP, HEIGHT, ROW_GAP), self.bookings.items(), strict=False)
            for y, (number, (name, day)) in rows:
                write(30, y, number)
                write(130, y, name)
                write(340, y, day)
        else:
            write(30, 100, f"Booking {self.open}: {self.bookings[self.open][0]}")
            write(30, 200, "Day")
        for button in self.buttons():
            ready = self.typing and button.action == "box"  # show where typing will go
            pen.rectangle(button.box, outline="blue" if ready else "black", width=5 if ready else 2)
            label = button.label + (" |" if ready else "")
            write(button.box[0] + 10, (button.box[1] + button.box[3]) // 2, label)
        stream = io.BytesIO()
        image.save(stream, "PNG")
        return stream.getvalue()


USUAL = {
    "104": ["M. Khan", "Friday"],
    "105": ["J. Silva", "Tuesday"],
    "106": ["A. Novak", "Thursday"],
}

CASES = [
    {
        "task": "Mr Khan rang. Move booking 104 to Monday, and save.",
        "bookings": USUAL, "number": "104", "day": "Monday", "recorded_row": 0,
    },
    {
        "task": "J. Silva rang. Move booking 105 to Saturday, and save.",
        "bookings": {"107": ["R. Haddad", "Monday"], **USUAL},  # a new booking sits on top
        "number": "105", "day": "Saturday", "recorded_row": 1,
    },
    {
        "task": "A. Novak rang. Move booking 106 to Wednesday, and save.",
        "bookings": USUAL, "number": "106", "day": "Wednesday", "recorded_row": 2,
        "notice": "Remember: the clippers are serviced today.",
    },
]
