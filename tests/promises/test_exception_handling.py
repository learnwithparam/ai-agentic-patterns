"""The promise: a lost reply never turns into a second car."""

from agentic_patterns.patterns import p12_exception_handling as taxi


def ride(rider="Rosa", wheelchair=False):
    return taxi.Ride(rider=rider, pickup="4 Elm Road", time="08:15", wheelchair=wheelchair)


def firms(faults):
    return taxi.make_firms({"faults": faults})


def test_lost_reply_books_one_car():
    both = firms({"rosa": "lost reply"})
    assert taxi.book_safely(ride(), both)
    assert both[0].bookings == [("rosa", False)]


def test_busy_system_is_tried_again():
    both = firms({"rosa": "busy"})
    assert taxi.book_safely(ride(), both)
    assert len(both[0].bookings) == 1


def test_wheelchair_ride_goes_to_the_next_firm():
    both = firms({})
    assert taxi.book_safely(ride("Ivy", wheelchair=True), both)
    assert both[1].bookings == [("ivy", True)]


def test_bad_address_goes_to_a_person():
    both = firms({"rosa": "bad address"})
    assert not taxi.book_safely(ride(), both)
    assert both[0].bookings == both[1].bookings == []
