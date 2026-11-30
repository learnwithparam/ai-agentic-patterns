"""Write the whole plan as data first, then let code check it and set the days."""

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "broken rules in the week plan"
BETTER = "lower"
GUARD = "plan_problems"
BROKEN = "return []"
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


class Job(BaseModel):
    task: str
    who: str
    after: list[str]
    only_on: str | None


class Plan(BaseModel):
    jobs: list[Job]


class Slot(BaseModel):
    task: str
    day: str


class Week(BaseModel):
    slots: list[Slot]


def naive(case: dict) -> dict:
    """Ask for the finished week in one go."""
    week = chat(
        f"{case['notes']}\n\nTasks: {', '.join(TASKS)}.\nGive each task one day from "
        f"{', '.join(DAYS)}. Follow every rule in the notes.",
        schema=Week,
    ).data
    return {slot.task: slot.day for slot in week.slots}


def pattern(case: dict) -> dict:
    plan = make_plan(case)
    show.step("plan", {j.task: j.after for j in plan.jobs if j.after})
    week = schedule(plan.jobs)
    if week is None:
        raise RuntimeError("no week fits this plan, so a person must look at the notes")
    return week


def make_plan(case: dict) -> Plan:
    """Step 1: the model lists what each job needs. It picks no days."""
    prompt = (
        f"{case['notes']}\n\nTasks, use these exact names: {', '.join(TASKS)}.\n"
        "For each task give: who does it, which tasks must be finished on an earlier day "
        f"(after), and the only day it can happen, or null (only_on, one of {', '.join(DAYS)})."
    )
    for _ in range(3):
        plan = chat(prompt, schema=Plan).data
        problems = plan_problems(plan)
        if not problems:
            return plan
        show.step("plan sent back", problems)
        prompt += f"\nYour last plan had problems: {problems}. Fix them."
    raise RuntimeError("no sound plan after three tries")


def plan_problems(plan: Plan) -> list[str]:
    """The guard: every task once, only known names, and no circle of waiting."""
    names = [job.task for job in plan.jobs]
    found = [f"missing task: {t}" for t in TASKS if t not in names]
    found += [f"unknown task: {n}" for n in names if n not in TASKS]
    found += [f"unknown 'after': {a}" for job in plan.jobs for a in job.after if a not in names]
    left = {job.task: set(job.after) & set(names) for job in plan.jobs}
    while ready := [task for task, waits in left.items() if not waits & set(left)]:
        for task in ready:
            del left[task]
    return found + ([f"these wait for each other: {sorted(left)}"] if left else [])


def schedule(jobs: list[Job], placed: dict | None = None, busy: frozenset = frozenset()):
    """Step 2: code finds days. One person does one task a day."""
    placed = placed or {}
    todo = [job for job in jobs if job.task not in placed]
    if not todo:
        return placed
    job = next((j for j in todo if all(a in placed for a in j.after)), None)
    if job is None:
        return None
    first = max([DAYS.index(placed[a]) + 1 for a in job.after], default=0)
    for day in DAYS[first:]:
        if (job.only_on in (None, day)) and (job.who, day) not in busy:
            done = schedule(jobs, {**placed, job.task: day}, busy | {(job.who, day)})
            if done:
                return done
    return None


def broken_rules(truth: dict, week: dict) -> list[str]:
    index = {task: DAYS.index(day) for task, day in week.items() if day in DAYS}
    found = [f"{task}: no day" for task in TASKS if task not in index]
    booked: dict = {}
    for task, (who, after, only_on) in truth.items():
        if task not in index:
            continue
        if only_on and week[task] != only_on:
            found.append(f"{task}: not on {only_on}")
        found += [
            f"{task}: not after {a}" for a in after if a not in index or index[a] >= index[task]
        ]
        if (who, index[task]) in booked:
            found.append(f"{task}: {who} is busy")
        booked[(who, index[task])] = task
    return found


def measure(case: dict, week: dict) -> int:
    """Every rule the week breaks, counted by code from the true rules."""
    return len(broken_rules(case["truth"], week))


# PART 2: the tasks and the notes for each bakery

TASKS = [
    "test oven", "gas check", "flour delivery", "trial bake", "health inspection",
    "set up till", "train staff", "hang sign", "order boxes", "print menus",
    "tasting evening", "open the doors",
]

# For each task: who does it, what must be done on an earlier day, and any fixed day.
TRUTH = {
    "gas check": ("Ana", [], "Monday"),
    "test oven": ("Ben", ["gas check"], None),
    "flour delivery": ("Cleo", [], "Wednesday"),
    "trial bake": ("Ben", ["test oven", "flour delivery"], None),
    "health inspection": ("Ana", ["trial bake"], None),
    "set up till": ("Cleo", [], None),
    "train staff": ("Cleo", ["set up till"], None),
    "hang sign": ("Ana", [], "Tuesday"),
    "order boxes": ("Cleo", [], None),
    "print menus": ("Cleo", ["trial bake"], None),
    "tasting evening": ("Ben", ["health inspection", "print menus", "train staff"], None),
    "open the doors": ("Ana", ["tasting evening", "order boxes"], "Sunday"),
}

NOTES = (
    "Notes for the opening week. Each person can do one task a day.\n"
    "Ana (owner) does: gas check, hang sign, health inspection, open the doors.\n"
    "Ben (baker) does: test oven, trial bake, tasting evening.\n"
    "Cleo (helper) does: flour delivery, set up till, train staff, order boxes, print menus.\n"
    "The gas engineer can only come on Monday. The oven cannot be lit before the gas check.\n"
    "The mill only delivers on Wednesday. The trial bake needs a tested oven and that flour.\n"
    "The inspector wants to see real food, so the inspection follows the trial bake.\n"
    "Menus list only what passed the trial bake. Staff learn on the working till.\n"
    "The tasting evening needs a passed inspection, printed menus and trained staff.\n"
    "The sign fitter is free only on Tuesday. Doors open on Sunday, after the tasting and "
    "once the boxes are ordered.\n"
    "'After' always means on a later day, never the same day."
)

LATE_NOTES = NOTES.replace("The mill only delivers on Wednesday", "The mill now delivers "
                           "only on Tuesday").replace("Doors open on Sunday", "Doors open on "
                                                      "Saturday")
LATE = {**TRUTH, "flour delivery": ("Cleo", [], "Tuesday"),
        "open the doors": ("Ana", ["tasting evening", "order boxes"], "Saturday")}

CASES = [
    {"notes": NOTES, "truth": TRUTH},
    {"notes": LATE_NOTES, "truth": LATE},
    {"notes": NOTES + "\nThe printer asks for the box order to go in before menus are printed.",
     "truth": {**TRUTH, "print menus": ("Cleo", ["trial bake", "order boxes"], None)}},
]
