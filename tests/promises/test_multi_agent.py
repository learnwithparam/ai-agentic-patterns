"""The promise: a stop that breaks a leaflet rule is written again."""

from agentic_patterns.patterns import p07_multi_agent as leaflet
from agentic_patterns.testing import fake_model, says


def good_block(stop) -> str:
    price = f"${stop['price']}" if stop["price"] else "free"
    access = "step-free" if stop["step_free"] else "has steps"
    words = f"Opens {stop['opens']}, {price}, {access}. " + "Walk in and look around. " * 5
    return " ".join(words.split()[:32])


def test_a_stop_that_breaks_a_rule_is_written_again():
    stop = leaflet.CASES[0]["stops"][0]
    with fake_model(leaflet, says("Lovely place."), says(good_block(stop))) as requests:
        text = leaflet.stop_writer(stop)
    assert text == good_block(stop)
    assert len(requests) == 2


def test_a_stop_that_never_passes_is_not_printed():
    stop = leaflet.CASES[0]["stops"][0]
    with fake_model(leaflet, *[says("Lovely place.")] * leaflet.TRIES):
        assert leaflet.stop_writer(stop) == ""
