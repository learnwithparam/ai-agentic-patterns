# Plan before you act

## The problem

A new bakery has twelve jobs to do in its first week. Some jobs must come after others.
Some can only happen on one day. Each person can do one job a day.

The first try asks for the finished week in one go. The week looks tidy. It breaks some of the
rules.

## How it works

<!-- canvas -->
![Plan the week before picking any days.](../images/canvas/planning.svg)

Step through [Plan the week before picking any days](https://canvas.learnwithparam.com/case.html#patterns-foundations/6) one part at a time.
<!-- /canvas -->

Ask for a plan first, as data. Each job lists who does it and each dependency.

1. The model lists every job, who does it, and what must be done first. It picks no days.
2. Code checks the plan. No job may be missing and no jobs may wait in a circle.
3. Code tries days until every rule fits.

For example, the oven cannot be lit before the gas check. The plan says so.

### The flow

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

### Concepts

- A [plan](../glossary.md#c-plan) is the list of jobs before any day is set.
- A [dependency](../glossary.md#c-dependency) is a job that must be done first.

## Run it

```bash
uv run lab planning naive
uv run lab planning
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are three opening weeks. Code counts every rule that the final week breaks.

| Version | Broken rules |
| --- | --- |
| Ask for the week | 7<!-- from: docs/runs/planning.json#naive.value --> |
| Plan, then schedule | 0<!-- from: docs/runs/planning.json#pattern.value --> |

Now break it. Open the pattern file and find `plan_problems`. Make it return an empty list. Then
run the test:

```bash
uv run pytest tests/promises/test_planning.py
```

The test fails, because a plan with a missing job or a circle is now accepted.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- If you see "no week fits this plan", the plan and the notes cannot both be met. A person must look.

## What to watch for

The code can only keep rules that are in the plan. If the model misreads the notes, the
week can still be wrong.

Use code to set days when the rules are clear and strict.

## Where to go next

Go to [Validate model output](pydantic-validation.md). It checks each record the model fills in.
