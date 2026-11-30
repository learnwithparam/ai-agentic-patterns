# Compact a long history

## The problem

A customer calls because their broadband is down. The call is long. At the end, a ticket must go
to the engineer with six facts.

A model has a context window, so only so much of the call can be sent. The first try keeps the newest turns and drops
the rest. The account number was said at the start, so it is gone.

## How it works

<!-- canvas -->
![Compact a long call history.](../images/canvas/context-compaction.svg)

Step through [Compact a long call history](https://canvas.learnwithparam.com/case.html#patterns-context/1) one part at a time.
<!-- /canvas -->

Old turns are not thrown away. They are first turned into notes. This is compaction.

1. Turns are added one by one, as in a live call.
2. When the history passes the limit, the model rewrites the notes to take in the old turns.
3. A gate checks that every long number and part code is still in the new notes.
4. The ticket is written from the notes and the newest turns.

For example, the notes must keep the account number. If a draft drops it, code asks again. If the
second draft drops it too, code keeps the original line.

### The flow

```mermaid
sequenceDiagram
    participant Desk as Your code
    participant Model
    Desk->>Desk: add the next turn
    Desk->>Model: take these old turns into the notes
    Model-->>Desk: new notes
    alt a number or code is missing
        Desk->>Model: write the notes again
        opt it is still missing
            Desk->>Desk: keep the original line
        end
    else nothing is missing
        Desk->>Desk: keep the notes
    end
    Desk->>Model: fill the ticket from notes and new turns
    Model-->>Desk: ticket
```

### Concepts

- The limit stands in for the [context window](../glossary.md#c-context-window).
- Turning old turns into notes is [compaction](../glossary.md#c-compaction).
- The number check is a [gate](../glossary.md#c-gate).

## Run it

```bash
uv run lab context-compaction naive
uv run lab context-compaction
```

Add `--case 2` or `--case 3` for other callers. Watch the notes being written on screen.

## Prove it

There are three calls and six facts per ticket. Both versions send about 1500 characters of the
call. Code compares each field with what was said, out of 18.

| Version | Correct fields | Tokens used |
| --- | --- | --- |
| Newest turns only | 8<!-- from: docs/runs/context-compaction.json#naive.value --> | 3490<!-- from: docs/runs/context-compaction.json#naive.tokens --> |
| Notes and newest turns | 18<!-- from: docs/runs/context-compaction.json#pattern.value --> | 7780<!-- from: docs/runs/context-compaction.json#pattern.tokens --> |

The fix costs more tokens in total. Writing notes takes extra calls.

Now break it. Open the pattern file and find `lost_details`. Make it return an empty list. Then
run the test:

```bash
uv run pytest tests/promises/test_context_compaction.py
```

The test fails, because notes that lost a number are now accepted.

## Stuck points

- The limit is counted in characters, to keep the code short. Real systems count tokens.
- Notes that grow past the limit leave no room for new turns. Ask for a short note.

## What to watch for

These calls are short enough to send whole. The limit is small on purpose, so you can see the
problem. If your whole history fits and costs little, send it all.

The check only knows numbers and codes. It cannot see a lost colour, day or promise. Notes can
also keep an old fact after it changed.

## Where to go next

Go to [Isolate work in subagents](subagent-isolation.md). It keeps big text out of the history
from the start.
