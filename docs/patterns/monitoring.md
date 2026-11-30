# Trace every call

## The problem

A phone shop has a chat helper. It looks up prices, stock and repair times. Some of those shop
systems break without anyone seeing.

The first try logs each question and answer. It flags answers that sound like trouble. A kind
sorry about a cracked screen can get flagged. A calm answer from a broken system can slip by.

## How it works

<!-- canvas -->
![Trace every chat to catch faults.](../images/canvas/monitoring.svg)

Step through [Trace every chat to catch faults](https://canvas.learnwithparam.com/case.html#patterns-production/3) one part at a time.
<!-- /canvas -->

Record each step, then check the record with code. The record is a trace.

1. Save each model call, each tool call and what the tool gave back.
2. Raise an alarm when a tool fails or comes back empty.
3. Raise one when the answer has a price that no tool gave.
4. Raise one when a chat takes too many model calls.

For example, the stock system returns nothing. The helper says it cannot see any. The trace
shows the empty reply, so the chat is flagged for a person to look at.

### The flow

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

### Concepts

- The record of steps is a [trace](../glossary.md#c-trace).
- A rule that calls for a person is an [alarm](../glossary.md#c-alarm).

## Run it

```bash
uv run lab monitoring naive
uv run lab monitoring
```

The run prints each step of each chat. Try `--case 2` and `--case 3`.

## Prove it

There are eleven chats in three shops. In some, a shop system is broken. A chat is judged right
when it is flagged exactly when something broke.

| Version | Chats judged right |
| --- | --- |
| Log the answers | 8<!-- from: docs/runs/monitoring.json#naive.value --> |
| Trace and alarms | 11<!-- from: docs/runs/monitoring.json#pattern.value --> |

Now break it. Open the pattern file and find `alarms`. Make it return an empty list. Then run the test:

```bash
uv run pytest tests/promises/test_monitoring.py
```

The test fails, because a broken system now raises nothing.

## Stuck points

- The helper may word its answer in a new way each run. The word check moves with it. The trace
  check does not.
- A price written in words is not caught. Add that rule if your helper does it.

## What to watch for

A trace holds what customers typed. Keep it private and delete it in time.

Alarms only catch what you wrote a rule for. A tool that returns a wrong but normal looking
price passes. Compare a sample with the true list.

## Where to go next

Go to [Rank work by rules](prioritization.md). It decides what to do first.
