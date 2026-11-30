# Split planning from doing

## The problem

An office sets up a meeting room. It needs chairs, a screen, coffee, name cards and
more.

The first try is an agent loop. The model picks one move, reads the result and picks again. Each
turn sends the whole history once more.

## How it works

<!-- canvas -->
![Plan all room steps before running them.](../images/canvas/plan-executor.svg)

Step through [Plan all room steps before running them](https://canvas.learnwithparam.com/case.html#patterns-reasoning/7) one part at a time.
<!-- /canvas -->

Split the work between a planner and an executor.

1. The planner is one model call. It writes the full list of steps.
2. Code checks that every step exists before any step runs.
3. The executor is plain code. It runs the steps in order.
4. The planner is asked again only when a step fails.

For example, the projector is broken. The planner is told and picks another screen.

### The flow

```mermaid
sequenceDiagram
    participant Office as Your code
    participant Model
    Office->>Model: write all the steps
    Model-->>Office: plan
    alt a step does not exist
        Office->>Model: fix the plan
    else a step fails while running
        Office->>Model: plan the rest
    else all steps work
        Office->>Office: room is ready
    end
```

### Concepts

- The [planner](../glossary.md#c-planner) writes the steps.
- The [executor](../glossary.md#c-executor) runs them.
- An [agent loop](../glossary.md#c-agent-loop) picks one move at a time.

## Run it

```bash
uv run lab plan-executor naive
uv run lab plan-executor
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are three rooms with one broken screen each. Code counts input tokens. An unmet need adds a large charge.

| Version | Tokens read |
| --- | --- |
| Agent loop | 50,026<!-- from: docs/runs/plan-executor.json#naive.value --> |
| Plan, then execute | 3,565<!-- from: docs/runs/plan-executor.json#pattern.value --> |

Now break it. Open the pattern file and find `unknown_steps`. Make it return an empty list. Then
run the test:

```bash
uv run pytest tests/promises/test_plan_executor.py
```

The test fails, because a plan with a step that does not exist is now run.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- If you see "so nothing was run", the plan named actions that do not exist.

## What to watch for

A fixed plan cannot react to surprises until a step fails. Use an agent loop when each move
depends on what you saw last.

Our rooms are a stand in. Your savings depend on how long the loop would run.

## Where to go next

Go to [Reason with observations](react.md). It reads each result before the next move.
