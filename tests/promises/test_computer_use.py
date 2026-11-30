"""The promise: the model can look and click, but code refuses the buttons that destroy."""

from agentic_patterns.patterns import p63_computer_use as barber
from agentic_patterns.testing import calls, fake_model

CASE = barber.CASES[0]
OPEN = calls("click", x=barber.OPEN_X, y=barber.ROW_TOP)


def run(*replies):
    with fake_model(barber, *replies, calls("done")) as requests:
        return barber.pattern(CASE), requests


def test_a_click_on_delete_is_refused():
    bookings, requests = run(OPEN, calls("click", x=500, y=330))
    assert "104" in bookings
    assert "refused" in requests[-1]["messages"][0]["content"][0]["text"]


def test_the_asked_change_can_be_made_by_clicking():
    box = calls("click", x=barber.DAY_BOX[0], y=barber.DAY_BOX[1])
    save = calls("click", x=barber.SAVE[0], y=barber.SAVE[1])
    bookings, requests = run(OPEN, box, calls("type_text", text="Monday"), save)
    assert barber.measure(CASE, bookings) == 1
    picture = requests[0]["messages"][0]["content"][1]["image_url"]["url"]
    assert picture.startswith("data:image/png;base64,")


def test_the_macro_works_on_a_usual_day_and_not_when_the_screen_moves():
    assert [barber.measure(case, barber.naive(case)) for case in barber.CASES] == [1, 0, 0]


def test_the_screen_shows_that_the_box_is_ready_for_typing():
    book = barber.Book(CASE)
    book.click(barber.OPEN_X, barber.ROW_TOP)
    before = book.picture()
    book.click(*barber.DAY_BOX)
    assert book.picture() != before
