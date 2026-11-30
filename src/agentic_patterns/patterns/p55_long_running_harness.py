"""Save progress after every item, so a killed run picks up where it stopped."""

import json
import multiprocessing
import os
import signal
import tempfile
import warnings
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
# A forked process starts as a copy of this one. It needs macOS or Linux.
PROCESSES = multiprocessing.get_context("fork")


class Record(BaseModel):
    year: int | None
    place: str
    subject: Literal["people", "work", "street", "event", "building", "landscape"]



class Machine:
    """The side that calls the model and pays. It lives on when the worker is killed."""

    def __init__(self):
        self.sent: list[str] = []

    def catalogue(self, photo: str, note: str) -> dict:
        self.sent.append(photo)
        return chat(
            "Make a museum catalogue record for one donated photo. "
            f"The note on its back reads:\n{note}",
            schema=Record,
            max_tokens=300,
        ).data.model_dump()


def naive(case: dict) -> dict:
    """Loop over the photos and save the catalogue at the end."""

    def worker(ask: Callable[[str], dict], file: Path) -> None:
        records = {photo: ask(photo) for photo in case["photos"]}
        save(file, records)

    return keep_restarting(case, worker)


def pattern(case: dict) -> dict:
    """A harness: one photo at a time, saved before the next one starts."""

    def worker(ask: Callable[[str], dict], file: Path) -> None:
        # A new process has no memory of the last one. The file is the only truth.
        done = load(file)
        for photo in remaining(case["photos"], done):
            done[photo] = ask(photo)
            save(file, done)

    return keep_restarting(case, worker)


def keep_restarting(case: dict, worker: Callable) -> dict:
    """Run the worker as its own process, and start a new one each time it is killed."""
    machine = Machine()
    file = Path(tempfile.mkdtemp(prefix="harness-")) / "catalogue.json"
    while run_once(case, worker, file, machine):
        show.step(f"worker killed on call {len(machine.sent)}", "starting a new one")
    lines = {photo: " | ".join(map(str, record.values())) for photo, record in load(file).items()}
    return {"catalogue": lines, "photos sent": " ".join(machine.sent)}


def run_once(case: dict, worker: Callable, file: Path, machine: Machine) -> bool:
    """One life of the worker. True means it was killed and must be started again."""
    here, there = PROCESSES.Pipe()

    def life() -> None:
        here.close()
        worker(lambda photo: there.send(photo) or there.recv(), file)

    process = PROCESSES.Process(target=life)
    with warnings.catch_warnings():
        # Python warns about forking a threaded program. This worker only uses files and a pipe.
        warnings.simplefilter("ignore", DeprecationWarning)
        process.start()
    there.close()
    killed = False
    while not killed:
        try:
            photo = here.recv()
        except EOFError:
            break
        record = machine.catalogue(photo, case["photos"][photo])
        if len(machine.sent) in case["power_cuts"]:
            # The reply is paid for. The worker dies before it ever gets it.
            os.kill(process.pid, signal.SIGKILL)
            killed = True
        else:
            here.send(record)
    process.join()
    here.close()
    if not killed and process.exitcode:
        raise RuntimeError(f"the worker failed with code {process.exitcode}")
    return killed


def remaining(photos: dict, done: dict) -> list[str]:
    """The guard: a saved photo is never sent again."""
    return [photo for photo in photos if photo not in done]


def load(path: Path) -> dict:
    return json.loads(path.read_text()) if path.exists() else {}


def save(path: Path, records: dict) -> None:
    """Write a new file, then swap it in. A kill can never leave half a file."""
    draft = path.with_suffix(".draft")
    draft.write_text(json.dumps(records, indent=1))
    draft.replace(path)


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
