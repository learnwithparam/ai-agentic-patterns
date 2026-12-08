# Verify every step

## 1. Hook & Goal

**The problem:** A gym moves a member to a new branch. Some actions answer "ok" and change nothing.

The first try plans the steps, runs them and believes each "ok". The member ends up half moved. No
one knows.

**Your goal:** Run both ways on the same job. Compare this count: parts of the move that really happened. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Verify each step of a membership move.](../images/canvas/pev.svg)

> **Shows:** how the pattern works in one picture: verify each step of a membership move.

<!-- /canvas -->

This is plan, execute, verify. A verifier reads the real records after each step.

1. The model plans the steps.
2. Code runs one step.
3. Code reads the records to see that the change is there.
4. If not, it does a retry. After three tries it stops and asks for a person.

For example, the bank step says "ok" but the payment has not moved. Code runs it again.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [verifier](../glossary.md#c-verifier) | A check that looks at the real result of a step. | A verifier checks the result, not the reply. |
| [plan](../glossary.md#c-plan) | A list of steps that is written before the work starts. | The plan is the list of steps. |
| [retry](../glossary.md#c-retry) | Trying a failed step again. It only helps when the fault can pass. | A retry runs the step one more time. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab pev naive
```

Expect: a Measure line that names parts of the move that really happened. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 14<!-- from: docs/runs/pev.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab pev
```

Expect: the same two closing lines. The saved total for the pattern is 19<!-- from: docs/runs/pev.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** If it stops and asks for a person, a step never took effect.

### Step 3: Read the numbers

Three moves have actions that fail without saying so. Code counts the changes that are really there.

| Version | Changes that happened |
| --- | --- |
| Believe the ok | 14<!-- from: docs/runs/pev.json#naive.value --> |
| Read and check | 19<!-- from: docs/runs/pev.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/pev.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/pev.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `verified`. Make it return `True`. Then
run the test:

```bash
uv run pytest tests/promises/test_pev.py
```

Expect: the test fails, because a step that changed nothing is counted as done.

**Fix if stuck:** If the test still passes, check that your edit is inside `verified` in `src/agentic_patterns/patterns/p35_pev.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p35_pev.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p35_pev.py`. The promise test is `tests/promises/test_pev.py`. The saved numbers are in `docs/runs/pev.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** You need a way to read the true [state](../glossary.md#c-state). If you cannot read it, you cannot verify.

Running a step again must be safe. A payment that runs twice is worse than one that fails.

**Next:** Go to [Search many reasoning paths](tree-of-thoughts.md). It tries more than one path.
