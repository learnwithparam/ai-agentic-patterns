"""Pass one typed message between agents, so no field gets lost on the way."""

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "correct fields on the driver's ticket"
BETTER = "higher"
REPEATS = 3  # the gap is small, so every case runs three times
GUARD = "missing_fields"
BROKEN = "return []"


class Order(BaseModel):
    recipient: str
    address: str
    door_code: str
    deliver_between: str
    card_message: str
    bouquet: str
    allergy: str
    payment_taken: str


class Ticket(BaseModel):
    recipient: str
    address: str
    door_code: str
    deliver_between: str
    card_message: str
    allergy: str


def naive(case: dict) -> Ticket:
    """Each agent writes a short note for the next one, as people do."""
    desk_note = chat(
        "You run the order desk of a flower shop. Write a short handover note for the florist "
        f"who will make this order.\n\n{case['call']}"
    ).text
    show.step("desk to florist", desk_note)
    florist_note = chat(
        "You are the florist. You made the bouquet. Write a short handover note for the "
        f"delivery driver.\n\nNote from the desk:\n{desk_note}"
    ).text
    show.step("florist to driver", florist_note)
    round_note = chat(
        "You plan the delivery round. Write this stop's short entry for the driver's round "
        f"sheet.\n\nNote from the florist:\n{florist_note}"
    ).text
    show.step("planner to driver", round_note)
    return chat(
        f"Fill in the driver's ticket from this entry. Use 'none' if unknown.\n\n{round_note}",
        schema=Ticket,
    ).data


def pattern(case: dict) -> Ticket:
    order = desk_agent(case["call"])
    show.step("desk to florist", order.model_dump())
    florist_work = chat(
        f"You are the florist. In one line, say how you will make this bouquet: {order.bouquet}. "
        f"Allergy to respect: {order.allergy}."
    ).text
    show.step("florist's own work note", florist_work)
    return driver_ticket(order)


def desk_agent(call: str) -> Order:
    """The desk agent fills the message. Code sends it back while a field is empty."""
    prompt = (
        "Record this flower order. Copy names, codes, times and the card message word for word. "
        f"Write 'none' only when the caller gave nothing.\n\n{call}"
    )
    for _ in range(2):
        order = chat(prompt, schema=Order).data
        missing = missing_fields(order)
        if not missing:
            return order
        show.step("message refused", missing)
        prompt += f"\nThese fields were empty: {', '.join(missing)}."
    raise RuntimeError("the order is not complete, so it is not handed over")


def missing_fields(order: Order) -> list[str]:
    """The guard: a message with an empty field is not passed on."""
    return [name for name, value in order.model_dump().items() if not value.strip()]


def driver_ticket(order: Order) -> Ticket:
    """The driver takes fields straight from the message. Nothing is retold."""
    return Ticket(**order.model_dump(include=set(Ticket.model_fields)))


def measure(case: dict, ticket: Ticket) -> int:
    """How many ticket fields still hold what the caller said."""
    made = ticket.model_dump()
    return sum(
        all(word.lower() in made[name].lower() for word in words)
        for name, words in case["truth"].items()
    )


# PART 2: the phone calls

CASES = [
    {
        "call": "Hello, it's Dana. I want the spring bouquet for my mum, Mrs. Ines Moreau, at "
        "Flat 12, 48 Orchard Lane. The door code is 7731. Bring it between 2 and 4 in the "
        "afternoon. The card should say 'Proud of you every single day'. She is allergic to "
        "lilies, so none of those. I paid by card already. Oh, and the weather is lovely here.",
        "truth": {
            "recipient": ["Moreau"],
            "address": ["12", "48 Orchard"],
            "door_code": ["7731"],
            "deliver_between": ["2", "4"],
            "card_message": ["Proud of you every single day"],
            "allergy": ["lil"],
        },
    },
    {
        "call": "Hi, Sam here. A white rose bunch for Tobias Wren at the clinic, 9 Mill Street, "
        "second floor. Staff door code is B204. Only between 11 and half past 11, he has "
        "patients after. Card: 'Ten years. Still my favourite.' He gets bad hay fever from "
        "eucalyptus. I will pay cash to the driver.",
        "truth": {
            "recipient": ["Wren"],
            "address": ["9 Mill", "second"],
            "door_code": ["B204"],
            "deliver_between": ["11", "30"],
            "card_message": ["Ten years. Still my favourite"],
            "allergy": ["eucalyptus"],
        },
    },
    {
        "call": "It's Priya. Sunflowers for my neighbour Ola Brandt, 3 Canal Walk. The gate code "
        "is 0915 and the dog is friendly. After 5 but before 6, please. Card message: 'Get well "
        "soon, soup is on the way'. No known allergies. Invoice my account.",
        "truth": {
            "recipient": ["Brandt"],
            "address": ["3 Canal"],
            "door_code": ["0915"],
            "deliver_between": ["5", "6"],
            "card_message": ["Get well soon, soup is on the way"],
            "allergy": ["no"],
        },
    },
]
