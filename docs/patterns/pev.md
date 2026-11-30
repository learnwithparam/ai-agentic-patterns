# Verify every step

## The problem

A gym moves a member to a new branch. Some actions answer "ok" and change nothing.

The first try plans the steps, runs them and believes each "ok". The member ends up half moved. No
one knows.

## How it works

<!-- canvas -->
![Verify each step of a membership move.](../images/canvas/pev.svg)

Step through [Verify each step of a membership move](https://canvas.learnwithparam.com/case.html#patterns-reasoning/9) one part at a time.
<!-- /canvas -->

This is plan, execute, verify. A verifier reads the real records after each step.

1. The model plans the steps.
2. Code runs one step.
3. Code reads the records to see that the change is there.
4. If not, it does a retry. After three tries it stops and asks for a person.

For example, the bank step says "ok" but the payment has not moved. Code runs it again.

### The flow

```mermaid
sequenceDiagram
    participant App as Your code
    participant Gym as Booking system
    App->>Gym: do one step
    Gym-->>App: ok
    App->>Gym: read the records
    alt the change is there
        App->>App: next step
    else nothing changed
        App->>Gym: try again
        App->>App: after three tries, stop
    end
```

### Concepts

- A [verifier](../glossary.md#c-verifier) checks the result, not the reply.
- The [plan](../glossary.md#c-plan) is the list of steps.
- A [retry](../glossary.md#c-retry) runs the step one more time.

## Run it

```bash
uv run lab pev naive
uv run lab pev
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

Three moves have actions that fail without saying so. Code counts the changes that are really there.

| Version | Changes that happened |
| --- | --- |
| Believe the ok | 14<!-- from: docs/runs/pev.json#naive.value --> |
| Read and check | 19<!-- from: docs/runs/pev.json#pattern.value --> |

Now break it. Open the pattern file and find `verified`. Make it return `True`. Then
run the test:

```bash
uv run pytest tests/promises/test_pev.py
```

The test fails, because a step that changed nothing is counted as done.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- If it stops and asks for a person, a step never took effect.

## What to watch for

You need a way to read the true state. If you cannot read it, you cannot verify.

Running a step again must be safe. A payment that runs twice is worse than one that fails.

## Where to go next

Go to [Search many reasoning paths](tree-of-thoughts.md). It tries more than one path.
