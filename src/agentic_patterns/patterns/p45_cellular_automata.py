"""Let each floor square learn its distance from its neighbours, then walk downhill."""

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "shortest legal routes"
BETTER = "higher"
GUARD = "open_neighbours"
BROKEN = (
    "return [(cell[0] + dr, cell[1] + dc) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))]"
)
STEPS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}


class Route(BaseModel):
    moves: str


class Pick(BaseModel):
    shelf: str


def naive(case: dict) -> dict:
    """The model reads the floor map and writes the walking moves itself."""
    shelf = read_shelf(case["request"])
    route = chat(
        f"{LEGEND}\n\n{case['floor']}\n\nGive the shortest route from P to shelf {shelf} as "
        "one string of moves U, D, L and R. Stop on the shelf letter. Never walk through #.",
        schema=Route,
    ).data
    return {"shelf": shelf, "moves": route.moves.upper()}


def pattern(case: dict) -> dict:
    shelf = read_shelf(case["request"])
    floor = case["floor"].split()
    target = find(floor, shelf)
    distance = spread(floor, target)
    show.step("rounds until the whole floor knows its distance", max(distance.values()))
    return {"shelf": shelf, "moves": walk(floor, distance, find(floor, "P"))}


def read_shelf(request: str) -> str:
    """The model's only job: turn the picker's words into a shelf letter."""
    return chat(
        f"{STOCK}\n\nRequest: {request}\n\nWhich shelf letter holds it?", schema=Pick
    ).data.shelf.strip().upper()[:1]


def spread(floor: list[str], target: tuple) -> dict:
    """Each round, every square takes its best neighbour's number plus one."""
    distance = {target: 0}
    changed = True
    while changed:
        changed = False
        for row, line in enumerate(floor):
            for column, square in enumerate(line):
                cell = (row, column)
                if square == "#" or cell == target:
                    continue
                near = [distance[n] for n in open_neighbours(floor, cell) if n in distance]
                if near and min(near) + 1 < distance.get(cell, 10**6):
                    distance[cell] = min(near) + 1
                    changed = True
    return distance


def open_neighbours(floor: list[str], cell: tuple) -> list[tuple]:
    """The guard: a wall or the edge of the floor is never a neighbour."""
    found = []
    for down, right in STEPS.values():
        row, column = cell[0] + down, cell[1] + right
        if 0 <= row < len(floor) and 0 <= column < len(floor[0]) and floor[row][column] != "#":
            found.append((row, column))
    return found


def walk(floor: list[str], distance: dict, start: tuple) -> str:
    """Always step to a neighbour that is one closer."""
    if start not in distance:
        raise RuntimeError("no open path to that shelf")
    moves, here = "", start
    while distance[here] > 0:
        for letter, (down, right) in STEPS.items():
            there = (here[0] + down, here[1] + right)
            if distance.get(there) == distance[here] - 1:
                moves, here = moves + letter, there
                break
    return moves


def find(floor: list[str], mark: str) -> tuple:
    return next((r, line.index(mark)) for r, line in enumerate(floor) if mark in line)


def follows(floor: list[str], moves: str, start: tuple) -> tuple | None:
    """Where the moves end up, or nothing if they hit a wall or leave the floor."""
    row, column = start
    for letter in moves:
        down, right = STEPS.get(letter, (0, 0))
        row, column = row + down, column + right
        inside = 0 <= row < len(floor) and 0 <= column < len(floor[0])
        if letter not in STEPS or not inside or floor[row][column] == "#":
            return None
    return row, column


def measure(case: dict, made: dict) -> int:
    """One point when the route reaches the right shelf by a shortest legal path."""
    floor = case["floor"].split()
    start, target = find(floor, "P"), find(floor, case["shelf"])
    best = case["steps"]
    return int(follows(floor, made["moves"], start) == target and len(made["moves"]) == best)


# PART 2: the warehouse floors. # is racking, P is the picker, letters are shelves.

LEGEND = "A warehouse floor map. # is a wall. . is open floor. P is the picker."

STOCK = "Shelf A holds kettles. Shelf B holds mugs. Shelf C holds lamps. Shelf D holds towels."

CASES = [
    {
        "request": "I need a box of mugs.",
        "shelf": "B",
        "steps": 43,
        "floor": """
P.....#.....
.####.#.###.
.#....#...#.
.#.######.#.
.#......#.#.
.######.#.#.
......#.#B#.
.####.#.###.
.#A...#.....
.########.C.
..........D.
""",
    },
    {
        "request": "Customer wants two of the desk lamps.",
        "shelf": "C",
        "steps": 25,
        "floor": """
P..#........
.#.#.######.
.#.#.#....#.
.#...#.##.#.
.#####.#..#.
.......#.##.
######.#.#..
.....#.#.#C.
.###.#...##.
...#.#####..
.#...A......
""",
    },
    {
        "request": "Fetch a stack of bath towels.",
        "shelf": "D",
        "steps": 57,
        "floor": """
.....#...P..
.###.#.####.
.#...#....#.
.#.######.#.
.#......#.#.
.######.#.#.
......#...#.
#####.###.#.
D...#...#...
..#.###.###.
..#.....#...
""",
    },
]
