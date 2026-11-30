"""Save progress after every item, so a killed run picks up where it stopped."""

import json
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import Literal

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "photos paid for twice"
BETTER = "lower"
GUARD = "remaining"
BROKEN = "return list(photos)"


class Record(BaseModel):
    year: int | None
    place: str
    subject: Literal["people", "work", "street", "event", "building", "landscape"]


class PowerCut(Exception):
    pass


class Machine:
    """Calls the model. It loses power on the calls the case names."""

    def __init__(self, power_cuts: list[int]):
        self.power_cuts = power_cuts
        self.sent: list[str] = []

    def catalogue(self, photo: str, note: str) -> dict:
        self.sent.append(photo)
        record = chat(
            "Make a museum catalogue record for one donated photo. "
            f"The note on its back reads:\n{note}",
            schema=Record,
            max_tokens=300,
        ).data
        if len(self.sent) in self.power_cuts:
            # The reply is paid for, and is lost before anything can save it.
            raise PowerCut(f"power cut while working on {photo}")
        return record.model_dump()


def naive(case: dict) -> dict:
    """Loop over the photos and save the catalogue at the end."""
    machine = Machine(case["power_cuts"])
    folder = new_folder()

    def worker() -> dict:
        records = {}
        for photo, note in case["photos"].items():
            records[photo] = machine.catalogue(photo, note)
        save(folder / "catalogue.json", records)
        return records

    return report(keep_restarting(worker), machine)


def pattern(case: dict) -> dict:
    """A harness: one photo at a time, saved before the next one starts."""
    machine = Machine(case["power_cuts"])
    folder = new_folder()
    progress = folder / "progress.json"

    def worker() -> dict:
        # Nothing is kept in memory between runs. The file is the only truth.
        done = load(progress)
        todo = remaining(case["photos"], done)
        show.step("starting", f"{len(done)} saved, {len(todo)} to do")
        for photo in todo:
            done[photo] = machine.catalogue(photo, case["photos"][photo])
            save(progress, done)
        return done

    return report(keep_restarting(worker), machine)


def report(records: dict, machine: Machine) -> dict:
    lines = {photo: " | ".join(map(str, record.values())) for photo, record in records.items()}
    return {"catalogue": lines, "photos sent": " ".join(machine.sent)}


def keep_restarting(worker: Callable[[], dict]) -> dict:
    """Plays the part of whoever switches the machine back on."""
    while True:
        try:
            return worker()
        except PowerCut as cut:
            show.step(str(cut), "restarting")


def remaining(photos: dict, done: dict) -> list[str]:
    """The guard: a saved photo is never sent again."""
    return [photo for photo in photos if photo not in done]


def load(path: Path) -> dict:
    return json.loads(path.read_text()) if path.exists() else {}


def save(path: Path, records: dict) -> None:
    """Write a new file, then swap it in. A cut can never leave half a file."""
    draft = path.with_suffix(".draft")
    draft.write_text(json.dumps(records, indent=1))
    draft.replace(path)


def new_folder() -> Path:
    return Path(tempfile.mkdtemp(prefix="harness-"))


def measure(case: dict, made: dict) -> int:
    """Photos sent to the model again, plus any photo left without a record."""
    sent = made["photos sent"].split()
    missing = set(case["photos"]) - set(made["catalogue"])
    return len(sent) - len(set(sent)) + len(missing)


# PART 2: the notes on the backs of the photos. The power cuts are the same for both.

HARBOUR = {
    "p01": "Herring boats at the north quay, 1928. Taken by Uncle Wil.",
    "p02": "The net menders outside Dunn's shed, summer 1931.",
    "p03": "Our wedding party on the chapel steps, June 1947.",
    "p04": "Fore Street after the flood. Water up to the post box. 1953.",
    "p05": "The new lifeboat house on opening day, 1961.",
    "p06": "Gran gutting fish at the market hall, about 1936.",
    "p07": "View from Beacon Head over the bay. No date.",
    "p08": "Carnival queen and her float, August 1958.",
    "p09": "The ice works before it was pulled down, 1969.",
    "p10": "Coal cart and horse on Chapel Hill, 1922.",
    "p11": "School football team with the county cup, 1950.",
    "p12": "Snow on the harbour wall, winter 1963.",
}
MILL = {
    "m01": "Weaving shed, Albion Mill, 1912. Mother is third from left.",
    "m02": "Mill chimney from the canal bridge, 1934.",
    "m03": "Works outing by coach to the seaside, July 1955.",
    "m04": "The strike meeting in Market Square, 1926.",
    "m05": "Night shift canteen, around 1944.",
    "m06": "Terraced houses on Cobden Street, 1960.",
    "m07": "Moor above the town with the reservoir. Undated.",
    "m08": "Whit Monday walk with banners, 1938.",
    "m09": "Dad repairing a loom, 1949.",
    "m10": "Demolition of the dye house, 1974.",
}
FARM = {
    "f01": "Haymaking on Low Field with the grey mare, 1919.",
    "f02": "The farmhouse before the new roof, 1933.",
    "f03": "Sheep sale at Kirby, autumn 1952.",
    "f04": "Land girls lifting potatoes, 1943.",
    "f05": "Harvest supper in the village hall, 1957.",
    "f06": "First tractor on the farm. Father at the wheel, 1948.",
    "f07": "The valley under frost. No date.",
    "f08": "Main street with the smithy, 1925.",
    "f09": "Shearing in the stone barn, 1964.",
}

CASES = [
    {"photos": HARBOUR, "power_cuts": [9]},
    {"photos": MILL, "power_cuts": [4, 8]},
    {"photos": FARM, "power_cuts": [7]},
]
