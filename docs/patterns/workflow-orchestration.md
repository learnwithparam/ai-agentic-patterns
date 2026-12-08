# Orchestrate a workflow

## 1. Hook & Goal

**The problem:** A landlord signs up a new tenant in six steps. The steps take money, send a lease and
set up a door key.

The first try is one script. A service stops answering half way. The job runs again from the top.
The tenant can pay twice, or a step never happens.

**Your goal:** Run both ways on the same job. Compare this count: actions done twice or missing. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Run a workflow with a step journal.](../images/canvas/workflow-orchestration.svg)

> **Shows:** how the pattern works in one picture: run a workflow with a step journal.

<!-- /canvas -->

This is a workflow. Code owns the order and keeps a journal in SQLite.

1. Code runs the steps in a fixed order.
2. After each step, code writes its name in the journal.
3. On a retry, code skips every step that is already there.
4. The model only writes the welcome note.

For example, the power service fails once. The deposit is not taken again.

```mermaid
sequenceDiagram
    participant Job as Your code
    participant World as Other services
    participant Book as Journal
    Job->>Book: is this step done
    alt it is done
        Job->>Job: skip it
    else it is new
        Job->>World: do the step
        Job->>Book: write it down
    end
    World--xJob: no answer, start again
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [workflow](../glossary.md#c-workflow) | Steps that your code runs in a set order. | A workflow is a set of steps that code runs in order. |
| [journal](../glossary.md#c-journal) | A saved list of the steps that are done. | The journal is the list of finished steps. |
| [retry](../glossary.md#c-retry) | Trying a failed step again. It only helps when the fault can pass. | A retry starts the job again after a failure. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab workflow-orchestration naive
```

Expect: a Measure line that names actions done twice or missing. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 19<!-- from: docs/runs/workflow-orchestration.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab workflow-orchestration
```

Expect: the same two closing lines. The saved total for the pattern is 0<!-- from: docs/runs/workflow-orchestration.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** If every step shows as skipped, an old journal is still there. Check where your store is kept.

### Step 3: Read the numbers

Three tenants hit services that fail. Code counts each action done twice or not at all.

| Version | Mistakes |
| --- | --- |
| One script | 19<!-- from: docs/runs/workflow-orchestration.json#naive.value --> |
| Workflow with a journal | 0<!-- from: docs/runs/workflow-orchestration.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/workflow-orchestration.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/workflow-orchestration.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `already_done`. Make it return `False`. Then
run the test:

```bash
uv run pytest tests/promises/test_workflow_orchestration.py
```

Expect: the test fails, because finished steps run a second time.

**Fix if stuck:** If the test still passes, check that your edit is inside `already_done` in `src/agentic_patterns/patterns/p24_workflow_orchestration.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p24_workflow_orchestration.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p24_workflow_orchestration.py`. The promise test is `tests/promises/test_workflow_orchestration.py`. The saved numbers are in `docs/runs/workflow-orchestration.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** Here a failing service stops before it acts. In real life it may act and then lose the
reply. Then you also need a key that lets the other service spot repeats.

A model call is not needed to keep order.

**Next:** Go to [Control flow with states](state-machines.md). It lets only some moves happen.
