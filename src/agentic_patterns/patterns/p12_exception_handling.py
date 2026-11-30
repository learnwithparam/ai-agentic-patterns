"""Treat each kind of failure its own way: check, retry, switch or hand over."""

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "riders handled right"
BETTER = "higher"
GUARD = "already_booked"
BROKEN = "return False"
TRIES = 3


class Ride(BaseModel):
    rider: str
    pickup: str
    time: str
    wheelchair: bool


class Busy(Exception):
    """Try again soon."""


class NoSuchCar(Exception):
    """This firm will never have it."""


class BadAddress(Exception):
    """No firm can use this address."""


class Firm:
    """A taxi firm's booking system, with the faults the case gives it."""

    def __init__(self, name: str, wheelchair: bool, faults: dict):
        self.name, self.wheelchair, self.faults = name, wheelchair, dict(faults)
        self.bookings: list[tuple] = []

    def book(self, ride: Ride) -> None:
        rider = ride.rider.split()[-1].lower()
        fault = self.faults.get(rider)
        if fault == "bad address":
            raise BadAddress("address not found")
        if ride.wheelchair and not self.wheelchair:
            raise NoSuchCar("no wheelchair cars in this fleet")
        if fault == "busy":
            del self.faults[rider]
            raise Busy("system busy")
        self.bookings.append((rider, ride.wheelchair))
        show.step(f"{self.name} books", rider)
        if fault == "lost reply":
            del self.faults[rider]
            raise TimeoutError("no reply, the car may or may not be booked")

    def has(self, ride: Ride) -> bool:
        return (ride.rider.split()[-1].lower(), ride.wheelchair) in self.bookings


def naive(case: dict) -> dict:
    """Try up to three times, whatever went wrong. Then give up."""
    firm, person = make_firms(case)[0], []
    for request in case["requests"]:
        ride = read_request(request)
        for _ in range(TRIES):
            try:
                firm.book(ride)
                break
            except Exception as error:
                show.step("failed, trying again", str(error))
        else:
            hand_over(ride, person)
    return {"booked": firm.bookings, "for a person": person}


def pattern(case: dict) -> dict:
    firms, person = make_firms(case), []
    for request in case["requests"]:
        ride = read_request(request)
        if not book_safely(ride, firms):
            hand_over(ride, person)
    return {"booked": [b for firm in firms for b in firm.bookings], "for a person": person}


def book_safely(ride: Ride, firms: list[Firm]) -> bool:
    for firm in firms:
        for _ in range(TRIES):
            try:
                firm.book(ride)
                return True
            except TimeoutError:
                if already_booked(firm, ride):
                    show.step("reply was lost, the car is booked", ride.rider)
                    return True
            except Busy:
                show.step("busy, trying again", ride.rider)
            except NoSuchCar as error:
                show.step(f"{firm.name} cannot, next firm", str(error))
                break
            except BadAddress as error:
                show.step("no retry can fix this", str(error))
                return False
    return False


def already_booked(firm: Firm, ride: Ride) -> bool:
    """The guard: after a lost reply, look before you book again."""
    return firm.has(ride)


def read_request(request: str) -> Ride:
    return chat(f"Read this taxi request. Rider is the first name.\n{request}", schema=Ride).data


def hand_over(ride: Ride, person: list) -> None:
    show.step("passed to a person", ride.rider)
    person.append(ride.rider.split()[-1].lower())


def make_firms(case: dict) -> list[Firm]:
    return [
        Firm("City Cabs", False, case["faults"]),
        Firm("Access Cars", True, case["faults"]),
    ]


def measure(case: dict, made: dict) -> int:
    """A rider is right with one correct car, or with a person told when no car can come."""
    right = 0
    for rider, wheelchair, can_come in case["truth"]:
        cars = [car for car in made["booked"] if car[0] == rider]
        if can_come:
            right += cars == [(rider, wheelchair)]
        else:
            right += not cars and rider in made["for a person"]
    return right


# PART 2: three mornings of requests. Faults say how the booking system misbehaves.

CASES = [
    {
        "requests": [
            "Rosa needs a taxi from 4 Elm Road at 08:15.",
            "Please collect Ben at 12 Quay Street, 09:00.",
            "Ivy uses a wheelchair. Pick up at 7 Mill Lane, 09:30.",
            "Taxi for Omar from the blue house past the old bridge, 10:00.",
        ],
        "faults": {"rosa": "lost reply", "ben": "busy", "omar": "bad address"},
        "truth": [("rosa", False, True), ("ben", False, True), ("ivy", True, True),
                  ("omar", False, False)],
    },
    {
        "requests": [
            "Hana, wheelchair user, from 30 Station Road at 07:45.",
            "Pick up Luis at 2 Bay View at 08:00.",
            "Mei needs a car from 18 Oak Close, 08:20.",
        ],
        "faults": {"hana": "lost reply", "luis": "lost reply", "mei": "busy"},
        "truth": [("hana", True, True), ("luis", False, True), ("mei", False, True)],
    },
    {
        "requests": [
            "Car for Theo at 5 Church Walk, 13:00.",
            "Anya is at the new flats, no number yet, 13:30.",
            "Gus needs a wheelchair taxi from 9 Park Row at 14:00.",
        ],
        "faults": {"theo": "lost reply", "anya": "bad address"},
        "truth": [("theo", False, True), ("anya", False, False), ("gus", True, True)],
    },
]
