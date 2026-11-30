"""Let code own the order of the steps and remember which ones are done."""

import sqlite3

from agentic_patterns import show
from agentic_patterns.llm import chat
from agentic_patterns.store import open_store

MEASURE = "actions done twice or missing"
BETTER = "lower"
GUARD = "already_done"
BROKEN = "return False"
SCHEMA = "create table if not exists done (step text primary key)"


class ServiceDown(RuntimeError):
    pass


class World:
    """The outside systems. Each action is real once it lands in the log."""

    def __init__(self, outages: tuple[str, ...]):
        self.log: list[str] = []
        self.outages = list(outages)

    def do(self, step: str) -> None:
        """A service in the outage list drops the reply once, before it acts."""
        if step in self.outages:
            self.outages.remove(step)
            raise ServiceDown(step)
        self.log.append(step)


def naive(case: dict) -> dict:
    """One script, top to bottom. When it fails, the job queue runs it again."""
    world = World(case["outages"])

    def script() -> str:
        for step in STEPS[:-1]:
            world.do(step)
        note = welcome(case)
        world.do(STEPS[-1])
        return note

    note = retry_job(script)
    return {"log": world.log, "welcome": note}


def pattern(case: dict) -> dict:
    world = World(case["outages"])
    journal = open_store("onboarding", SCHEMA)
    note = retry_job(lambda: onboard(case, world, journal))
    return {"log": world.log, "welcome": note}


def onboard(case: dict, world: World, journal: sqlite3.Connection) -> str:
    """The workflow: steps in order, each one skipped once it is in the journal."""
    note = ""
    for step in STEPS:
        if already_done(journal, step):
            show.step("skip, done before", step)
            continue
        if step == "send welcome":
            note = welcome(case)
        world.do(step)
        journal.execute("insert into done values (?)", (step,))
        journal.commit()
        show.step("done", step)
    return note


def already_done(journal: sqlite3.Connection, step: str) -> bool:
    """The guard: a finished step is never run a second time."""
    return journal.execute("select 1 from done where step = ?", (step,)).fetchone() is not None


def retry_job(job, tries: int = 5):
    """Both versions get the same job queue: on failure it starts the job again."""
    for _ in range(tries):
        try:
            return job()
        except ServiceDown as error:
            show.step("service did not answer, job restarts", str(error))
    raise RuntimeError("the job kept failing")


def welcome(case: dict) -> str:
    return chat(
        f"Write a three sentence welcome note to a new tenant. Name: {case['tenant']}. "
        f"Flat: {case['flat']}."
    ).text


def mistakes(log: list[str]) -> int:
    repeats = len(log) - len(set(log))
    return repeats + len(set(STEPS) - set(log))


def measure(case: dict, made: dict) -> int:
    """Count every repeated action and every action that never happened."""
    return mistakes(made["log"])


# PART 2: the steps and the new tenants. The outage list says which service fails once.

STEPS = [
    "check identity",
    "take deposit",
    "send lease to sign",
    "register utilities",
    "program door fob",
    "send welcome",
]

CASES = [
    {"tenant": "Dana Whit", "flat": "4B", "outages": ("register utilities",)},
    {"tenant": "Omar Haddad", "flat": "1A", "outages": ("program door fob", "send welcome")},
    {"tenant": "Yuki Tan", "flat": "7C", "outages": ("send lease to sign", "send welcome")},
]
