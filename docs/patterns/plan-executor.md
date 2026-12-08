# Split planning from doing

## 1. Hook & Goal

**The problem:** An office sets up a meeting room. It needs chairs, a screen, coffee, name cards and
more.

The first try is an agent loop. The model picks one move, reads the result and picks again. Each
turn sends the whole history once more.

**Your goal:** Run both ways on the same job. Compare this count: [tokens](../glossary.md#c-token) the model had to read. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Plan all room steps before running them.](../images/canvas/plan-executor.svg)

> **Shows:** how the pattern works in one picture: plan all room steps before running them.

<!-- /canvas -->

Split the work between a planner and an executor.

1. The planner is one model call. It writes the full list of steps.
2. Code checks that every step exists before any step runs.
3. The executor is plain code. It runs the steps in order.
4. The planner is asked again only when a step fails.

For example, the projector is broken. The planner is told and picks another screen.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [planner](../glossary.md#c-planner) | The part that writes the list of steps. | The planner writes the steps. |
| [executor](../glossary.md#c-executor) | The part that runs the steps. | The executor runs them. |
| [agent loop](../glossary.md#c-agent-loop) | The model asks for tools, again and again, until it can answer. | An agent loop picks one move at a time. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab plan-executor naive
```

Expect: a Measure line that names tokens the model had to read. A line with the calls, tokens and cost follows. The saved total for this version is 50,026<!-- from: docs/runs/plan-executor.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab plan-executor
```

Expect: the same two closing lines. The saved total for the pattern is 3,565<!-- from: docs/runs/plan-executor.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** If you see "so nothing was run", the [plan](../glossary.md#c-plan) named actions that do not exist.

### Step 3: Read the numbers

There are three rooms with one broken screen each. Code counts input tokens. An unmet need adds a large charge.

| Version | Tokens read |
| --- | --- |
| Agent loop | 50,026<!-- from: docs/runs/plan-executor.json#naive.value --> |
| Plan, then execute | 3,565<!-- from: docs/runs/plan-executor.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/plan-executor.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/plan-executor.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `unknown_steps`. Make it return an empty list. Then
run the test:

```bash
uv run pytest tests/promises/test_plan_executor.py
```

Expect: the test fails, because a plan with a step that does not exist is now run.

**Fix if stuck:** If the test still passes, check that your edit is inside `unknown_steps` in `src/agentic_patterns/patterns/p32_plan_executor.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p32_plan_executor.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p32_plan_executor.py`. The promise test is `tests/promises/test_plan_executor.py`. The saved numbers are in `docs/runs/plan-executor.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** A fixed plan cannot react to surprises until a step fails. Use an agent loop when each move
depends on what you saw last.

Our rooms are a stand in. Your savings depend on how long the loop would run.

**Next:** Go to [Reason with observations](react.md). It reads each result before the next move.
