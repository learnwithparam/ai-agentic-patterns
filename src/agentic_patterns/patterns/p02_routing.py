"""Pick the right desk first, then load only that desk's rules."""

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import METER, chat

MEASURE = "tokens the model had to read"
BETTER = "lower"
GUARD = "safe_desk"
BROKEN = "return name"
FALLBACK = "staff"


class Pick(BaseModel):
    desk: str


def naive(case: dict) -> dict:
    """One prompt holds every desk's rules and answers the message."""
    start = METER.input_tokens
    rules = "\n\n".join(DESKS.values())
    reply = chat(
        f"You answer gym members. These are the rules of every desk.\n\n{rules}\n\n"
        f"Member message:\n{case['message']}\n\n"
        f"Start with 'DESK: <name>', using one of: {', '.join(DESKS)}. Then reply to the member."
    ).text
    first = (reply.strip().splitlines() or [""])[0]
    desk = first.upper().removeprefix("DESK:").strip(" *.").lower()
    return {"desk": desk, "reply": reply, "tokens_read": METER.input_tokens - start}


def pattern(case: dict) -> dict:
    start = METER.input_tokens
    desk = route(case["message"])
    show.step("step 1, desk", desk)
    reply = answer(desk, case["message"])
    return {"desk": desk, "reply": reply, "tokens_read": METER.input_tokens - start}


def route(message: str) -> str:
    """A short request that only picks a desk. It never answers the member."""
    menu = "\n".join(f"{name}: {about}" for name, about in ABOUT.items())
    picked = chat(f"Which desk handles this message?\n{menu}\n\nMessage:\n{message}", schema=Pick)
    return safe_desk(picked.data.desk)


def safe_desk(name: str) -> str:
    """The guard: a desk that does not exist goes to a person."""
    name = name.strip().lower()
    return name if name in DESKS else FALLBACK


def answer(desk: str, message: str) -> str:
    """Only one desk's rules go with the message."""
    if desk == FALLBACK:
        return "A member of staff will read this and call you."
    return chat(f"{DESKS[desk]}\n\nReply to this member:\n{message}").text


def measure(case: dict, made: dict) -> int:
    """Input tokens used for one message. A wrong desk counts as every rule read twice."""
    penalty = 0 if made["desk"] == case["desk"] else 2 * sum(len(r) for r in DESKS.values()) // 4
    return made["tokens_read"] + penalty


# PART 2: the desks, their rules and the member messages

ABOUT = {
    "billing": "fees, charges, refunds, payment cards",
    "classes": "class booking, waiting lists, timetables, instructors",
    "membership": "joining, freezing, leaving, moving branch",
    "facilities": "lockers, showers, pool, broken machines, opening hours",
    "training": "personal training, programmes, inductions, injuries in training",
}

DESKS = {
    "billing": """BILLING DESK RULES
- The monthly fee is taken on the first working day of the month.
- A failed payment is tried again after five days. The late fee is 8 dollars.
- Refunds go back to the same card and take up to ten working days.
- A double charge is refunded in full. Ask for the date and the last four card digits.
- Never ask for the full card number or the security code.
- Joining fees are not refunded after the first visit.
- A price rise needs thirty days of written notice.
- Student and senior rates need proof once a year.
- Corporate rates are billed to the employer, and the member pays any top-up.
- A member can change the payment day once a year.
- Guest passes cost 12 dollars and are paid at the front desk.
- Sign off as 'The billing desk'.""",
    "classes": """CLASSES DESK RULES
- Classes open for booking seven days ahead at six in the morning.
- A member can hold at most five bookings at once.
- Cancel at least two hours ahead, or the class counts as missed.
- Three missed classes in a month pause booking for one week.
- A waiting list place moves up on its own, with a text message.
- Spin and reformer classes need a short intro session first.
- Anyone under sixteen needs a parent on site.
- The instructor may refuse entry five minutes after the start.
- A cancelled class is announced by text and the booking is not counted.
- Bring a towel. Water bottles with lids only in the studios.
- Timetable changes are posted every second Friday.
- Sign off as 'The classes desk'.""",
    "membership": """MEMBERSHIP DESK RULES
- A freeze lasts one to three months and costs 5 dollars each month.
- A freeze for injury is free with a doctor's note.
- Leaving needs thirty days of notice, counted from the day we receive it.
- A twelve month contract can end early only for injury or a move over 25 km away.
- Moving to another branch is free once a year.
- An upgrade starts at once. A downgrade starts next month.
- A couple plan needs both people at the same address.
- A new member has fourteen days to change their mind for a full refund.
- Referring a friend gives one free month after the friend's second payment.
- Lost entry cards cost 6 dollars to replace.
- Never promise to waive a fee. A manager decides that.
- Sign off as 'The membership desk'.""",
    "facilities": """FACILITIES DESK RULES
- The gym is open from six in the morning to ten at night on weekdays.
- Weekend hours are eight to eight. The pool closes one hour before the gym.
- Day lockers are emptied every night. Items are kept for fourteen days.
- Rented lockers cost 7 dollars a month.
- A broken machine gets a red tag. Ask for the machine number.
- Cold showers or no hot water are reported to the duty manager the same day.
- The sauna is for members aged eighteen and over.
- Parking is free for two hours with a plate entered at the desk.
- Lost property with cards or keys goes to the safe.
- Children use the family changing room.
- Filming other people is not allowed anywhere.
- Sign off as 'The facilities desk'.""",
    "training": """TRAINING DESK RULES
- Every new member can book one free induction.
- Personal training sells in packs of five or ten sessions.
- A session cancelled with less than a day of notice is used up.
- A member can change trainer once per pack without a fee.
- Unused sessions expire after six months.
- Never give medical advice. For pain, tell the member to stop and see a doctor.
- Chest pain, fainting or a head knock: tell them to call emergency services now.
- A written programme is reviewed every eight weeks.
- Trainers do not sell supplements.
- Small group training holds at most six people.
- Pregnant members need a midwife or doctor note before a new programme.
- Sign off as 'The training desk'.""",
}

CASES = [
    {
        "message": "I think you took the money out twice this month, can you check?",
        "desk": "billing",
    },
    {
        "message": "I'm moving across the country in spring so I won't be able to keep coming. "
        "What do I need to do?",
        "desk": "membership",
    },
    {
        "message": "The rowing machine by the window makes a grinding noise and the handle sticks.",
        "desk": "facilities",
    },
]
