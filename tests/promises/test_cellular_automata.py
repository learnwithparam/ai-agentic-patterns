"""The promise: the route never goes through a wall."""

from agentic_patterns.patterns import p45_cellular_automata as store
from agentic_patterns.testing import fake_model, says


def test_the_walls_are_never_a_next_step():
    grid = [".#", ".."]
    assert store.open_neighbours(grid, (0, 0)) == [(1, 0)]


def test_code_finds_a_shortest_legal_route():
    case = store.CASES[0]
    with fake_model(store, says(data=store.Pick(shelf=case["shelf"]))):
        route = store.pattern(case)
    assert store.measure(case, route) == 1
