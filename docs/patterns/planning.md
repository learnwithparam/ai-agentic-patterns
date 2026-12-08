# Plan before you act

## 1. Hook & Goal

**The problem:** A new bakery has twelve jobs to do in its first week. Some jobs must come after others.
Some can only happen on one day. Each person can do one job a day.

The first try asks for the finished week in one go. The week looks tidy. It breaks some of the
rules.

**Your goal:** Run both ways on the same job. Compare this count: broken rules in the week plan. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Plan the week before picking any days.](../images/canvas/planning.svg)

> **Shows:** how the pattern works in one picture: plan the week before picking any days.

<!-- /canvas -->

Ask for a plan first, as data. Each job lists who does it and each dependency.

1. The model lists every job, who does it, and what must be done first. It picks no days.
2. Code checks the plan. No job may be missing and no jobs may wait in a circle.
3. Code tries days until every rule fits.

For example, the oven cannot be lit before the gas check. The plan says so.

```mermaid
sequenceDiagram
    participant Shop as Your code
    participant Model
    Shop->>Model: list jobs and what comes first
    Model-->>Shop: plan
    alt the plan has a gap or a circle
        Shop->>Model: fix these problems
    else the plan is sound
        Shop->>Shop: set a day for each job
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [plan](../glossary.md#c-plan) | A list of steps that is written before the work starts. | A plan is the list of jobs before any day is set. |
| [dependency](../glossary.md#c-dependency) | One job that must be done before another can start. | A dependency is a job that must be done first. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab planning naive
```

Expect: a Measure line that names broken rules in the week plan. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 7<!-- from: docs/runs/planning.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab planning
```

Expect: the same two closing lines. The saved total for the pattern is 0<!-- from: docs/runs/planning.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** The words "no week fits this plan" mean the plan and notes clash. A person must look.

### Step 3: Read the numbers

There are three opening weeks. Code counts every rule that the final week breaks.

| Version | Broken rules |
| --- | --- |
| Ask for the week | 7<!-- from: docs/runs/planning.json#naive.value --> |
| Plan, then schedule | 0<!-- from: docs/runs/planning.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/planning.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/planning.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `plan_problems`. Make it return an empty list. Then
run the test:

```bash
uv run pytest tests/promises/test_planning.py
```

Expect: the test fails, because a plan with a missing job or a circle is now accepted.

**Fix if stuck:** If the test still passes, check that your edit is inside `plan_problems` in `src/agentic_patterns/patterns/p06_planning.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p06_planning.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p06_planning.py`. The promise test is `tests/promises/test_planning.py`. The saved numbers are in `docs/runs/planning.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The code can only keep rules that are in the plan. If the model misreads the notes, the
week can still be wrong.

Use code to set days when the rules are clear and strict.

**Next:** Go to [Validate model output](pydantic-validation.md). It checks each record the model fills in.
