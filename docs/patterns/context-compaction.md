# Compact a long history

## 1. Hook & Goal

**The problem:** A customer calls because their broadband is down. The call is long. At the end, a ticket must go
to the engineer with six [facts](../glossary.md#c-fact).

A model has a context window, so only so much of the call can be sent. The first try keeps the newest turns and drops
the rest. The account number was said at the start, so it is gone.

**Your goal:** Run both ways on the same job. Compare this count: correct ticket fields. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Compact a long call history.](../images/canvas/context-compaction.svg)

> **Shows:** how the pattern works in one picture: compact a long call history.

<!-- /canvas -->

Old turns are not thrown away. They are first turned into notes. This is compaction.

1. Turns are added one by one, as in a live call.
2. When the history passes the limit, the model rewrites the notes to take in the old turns.
3. A gate checks that every long number and part code is still in the new notes.
4. The ticket is written from the notes and the newest turns.

For example, the notes must keep the account number. If a draft drops it, code asks again. If the
second draft drops it too, code keeps the original line.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [context window](../glossary.md#c-context-window) | The text a model can read in one request. It has a top size, and you pay for what you send. | The limit stands in for the context window. |
| [compaction](../glossary.md#c-compaction) | Turning old history into short notes. The next request then stays small. | Turning old turns into notes is compaction. |
| [gate](../glossary.md#c-gate) | A check in code that work must pass. The model cannot talk its way past it. | The number check is a gate. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab context-compaction naive
```

Expect: a Measure line that names correct ticket fields. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 8<!-- from: docs/runs/context-compaction.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab context-compaction
```

Expect: the same two closing lines. The saved total for the pattern is 18<!-- from: docs/runs/context-compaction.json#pattern.value -->.

Add `--case 2` or `--case 3` for other callers. Watch the notes being written on screen.

**Fix if stuck:** The limit is counted in characters, to keep the code short. Real systems count tokens. Notes that grow past the limit leave no room for new turns. Ask for a short note.

### Step 3: Read the numbers

There are three calls and six facts per ticket. Both versions send about 1500 characters of the
call. Code compares each field with what was said, out of 18.

| Version | Correct fields | Tokens used |
| --- | --- | --- |
| Newest turns only | 8<!-- from: docs/runs/context-compaction.json#naive.value --> | 3490<!-- from: docs/runs/context-compaction.json#naive.tokens --> |
| Notes and newest turns | 18<!-- from: docs/runs/context-compaction.json#pattern.value --> | 7780<!-- from: docs/runs/context-compaction.json#pattern.tokens --> |

The fix costs more tokens in total. Writing notes takes extra calls.

Expect: the two numbers in the table are the totals saved in `docs/runs/context-compaction.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/context-compaction.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `lost_details`. Make it return an empty list. Then
run the test:

```bash
uv run pytest tests/promises/test_context_compaction.py
```

Expect: the test fails, because notes that lost a number are now accepted.

**Fix if stuck:** If the test still passes, check that your edit is inside `lost_details` in `src/agentic_patterns/patterns/p52_context_compaction.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p52_context_compaction.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p52_context_compaction.py`. The promise test is `tests/promises/test_context_compaction.py`. The saved numbers are in `docs/runs/context-compaction.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** These calls are short enough to send whole. The limit is small on purpose, so you can see the
problem. If your whole history fits and costs little, send it all.

The check only knows numbers and codes. It cannot see a lost colour, day or promise. Notes can
also keep an old fact after it changed.

**Next:** Go to [Isolate work in subagents](subagent-isolation.md). It keeps big text out of the history
from the start.
