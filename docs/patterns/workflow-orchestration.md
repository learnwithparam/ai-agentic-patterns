# Orchestrate a workflow

## The problem

A landlord signs up a new tenant in six steps. The steps take money, send a lease and
set up a door key.

The first try is one script. A service stops answering half way. The job runs again from the top.
The tenant can pay twice, or a step never happens.

## How it works

<!-- canvas -->
![Run a workflow with a step journal.](../images/canvas/workflow-orchestration.svg)

Step through [Run a workflow with a step journal](https://canvas.learnwithparam.com/case.html#patterns-foundations/8) one part at a time.
<!-- /canvas -->

This is a workflow. Code owns the order and keeps a journal in SQLite.

1. Code runs the steps in a fixed order.
2. After each step, code writes its name in the journal.
3. On a retry, code skips every step that is already there.
4. The model only writes the welcome note.

For example, the power service fails once. The deposit is not taken again.

### The flow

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

### Concepts

- A [workflow](../glossary.md#c-workflow) is a set of steps that code runs in order.
- The [journal](../glossary.md#c-journal) is the list of finished steps.
- A [retry](../glossary.md#c-retry) starts the job again after a failure.

## Run it

```bash
uv run lab workflow-orchestration naive
uv run lab workflow-orchestration
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

Three tenants hit services that fail. Code counts each action done twice or not at all.

| Version | Mistakes |
| --- | --- |
| One script | 19<!-- from: docs/runs/workflow-orchestration.json#naive.value --> |
| Workflow with a journal | 0<!-- from: docs/runs/workflow-orchestration.json#pattern.value --> |

Now break it. Open the pattern file and find `already_done`. Make it return `False`. Then
run the test:

```bash
uv run pytest tests/promises/test_workflow_orchestration.py
```

The test fails, because finished steps run a second time.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- If every step shows as skipped, an old journal is still there. Check where your store is kept.

## What to watch for

Here a failing service stops before it acts. In real life it may act and then lose the
reply. Then you also need a key that lets the other service spot repeats.

A model call is not needed to keep order.

## Where to go next

Go to [Control flow with states](state-machines.md). It lets only some moves happen.
