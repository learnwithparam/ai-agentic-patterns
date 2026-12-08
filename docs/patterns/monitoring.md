# Trace every call

## 1. Hook & Goal

**The problem:** A phone shop has a chat helper. It looks up prices, stock and repair times. Some of those shop
systems break without anyone seeing.

The first try logs each question and answer. It flags answers that sound like trouble. A kind
sorry about a cracked screen can get flagged. A calm answer from a broken system can slip by.

**Your goal:** Run both ways on the same job. Compare this count: chats judged right. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Trace every chat to catch faults.](../images/canvas/monitoring.svg)

> **Shows:** how the pattern works in one picture: trace every chat to catch faults.

<!-- /canvas -->

Record each step, then check the record with code. The record is a trace.

1. Save each model call, each [tool call](../glossary.md#c-tool-call) and what the [tool](../glossary.md#c-tool) gave back.
2. Raise an alarm when a tool fails or comes back empty.
3. Raise one when the answer has a price that no tool gave.
4. Raise one when a chat takes too many model calls.

For example, the stock system returns nothing. The helper says it cannot see any. The trace
shows the empty reply, so the chat is flagged for a person to look at.

```mermaid
sequenceDiagram
    participant Customer
    participant Helper
    participant Shop as Shop systems
    participant Watch as Your checks
    Customer->>Helper: is it in stock
    Helper->>Shop: look it up
    Shop-->>Helper: empty or failed
    Helper-->>Customer: a polite answer
    Helper->>Watch: the whole trace
    alt a step failed or came back empty
        Watch->>Watch: raise an alarm
    else every step is fine
        Watch->>Watch: stay quiet
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [trace](../glossary.md#c-trace) | A record of every step in one run, with what went in and what came out. | The record of steps is a trace. |
| [alarm](../glossary.md#c-alarm) | A rule over a trace that tells a person to look. | A rule that calls for a person is an alarm. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab monitoring naive
```

Expect: a Measure line that names chats judged right. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 8<!-- from: docs/runs/monitoring.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab monitoring
```

Expect: the same two closing lines. The saved total for the pattern is 11<!-- from: docs/runs/monitoring.json#pattern.value -->.

The run prints each step of each chat. Try `--case 2` and `--case 3`.

**Fix if stuck:** The helper may word its answer in a new way each run. The word check moves with it. The trace check does not. A price written in words is not caught. Add that rule if your helper does it.

### Step 3: Read the numbers

There are eleven chats in three shops. In some, a shop system is broken. A chat is judged right
when it is flagged exactly when something broke.

| Version | Chats judged right |
| --- | --- |
| Log the answers | 8<!-- from: docs/runs/monitoring.json#naive.value --> |
| Trace and alarms | 11<!-- from: docs/runs/monitoring.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/monitoring.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/monitoring.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `alarms`. Make it return an empty list. Then run the test:

```bash
uv run pytest tests/promises/test_monitoring.py
```

Expect: the test fails, because a broken system now raises nothing.

**Fix if stuck:** If the test still passes, check that your edit is inside `alarms` in `src/agentic_patterns/patterns/p19b_monitoring.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p19b_monitoring.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p19b_monitoring.py`. The promise test is `tests/promises/test_monitoring.py`. The saved numbers are in `docs/runs/monitoring.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** A trace holds what customers typed. Keep it private and delete it in time.

Alarms only catch what you wrote a rule for. A tool that returns a wrong but normal looking
price passes. Compare a sample with the true list.

**Next:** Go to [Rank work by rules](prioritization.md). It decides what to do first.
