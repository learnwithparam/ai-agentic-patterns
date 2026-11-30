"""The promise: a record that fails the typed rules never gets through as it is."""

import json

from agentic_patterns.patterns import p22_pydantic_validation as bookings
from agentic_patterns.testing import fake_model, says

GOOD = {
    "guest": "Priya", "arrive": "2026-03-13", "arrive_weekday": "Friday",
    "leave": "2026-03-16", "nights": 3, "people": 3, "ages_under_18": [6], "adults": 2,
    "children": 1, "room": "family",
}


def test_wrong_weekday_is_sent_back():
    wrong = {**GOOD, "arrive": "2026-03-12", "leave": "2026-03-15"}
    with fake_model(bookings, says(json.dumps(wrong)), says(json.dumps(GOOD))) as requests:
        record = bookings.read_booking("Friday week, three nights.")
    assert record == GOOD
    assert "is a Thursday" in requests[1]["prompt"]


def test_record_that_never_passes_goes_to_a_person():
    with fake_model(bookings, *[says("not json")] * bookings.TRIES):
        record = bookings.read_booking("hello")
    assert record == {"needs_a_person": "hello"}
