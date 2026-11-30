"""The promise: the order sent is the best one tried, not the last one."""

from agentic_patterns.patterns import p39_mental_loop as florist
from agentic_patterns.testing import fake_model, says

CASE = florist.CASES[0]


def order(stems):
    return says(data=florist.Order(stems_each_day=stems))


def test_best_pretend_run_wins():
    good = CASE["forecast"]
    bad = [0] * 7
    with fake_model(florist, order(bad), order(good), order(bad), order(bad)):
        sent = florist.pattern(CASE)
    assert sent == good


def test_pretend_shop_bins_old_stems():
    case = {"cost": 1.0, "price": 3.0, "life": 1, "cooler": 50}
    lost, _ = florist.simulate(case, [10], [4])
    assert lost == 6.0
