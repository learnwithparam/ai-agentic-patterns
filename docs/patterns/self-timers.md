# Set your own timers

## The problem

A dance school has families who have not paid class fees. Some write back with a day when they
will pay. The school wants one reminder, on the right day, and none after payment.

The first try is a daily job. Each day the model reads the whole story and says whom to remind.
It reminds some families again and again, and often too early. It also costs a call every day,
even when nothing is new.

## How it works

<!-- canvas -->
![Set timers to chase unpaid fees.](../images/canvas/self-timers.svg)

Step through [Set timers to chase unpaid fees](https://canvas.learnwithparam.com/case.html#patterns-always-on/2) one part at a time.
<!-- /canvas -->

The model reads each message once and picks a day. Code keeps that day as a timer.

1. At the start, each family has a timer for the default day.
2. A family writes. The model picks the day to look again.
3. Code moves that family's timer to the new day.
4. When a timer comes up, code reads the ledger. This gate lets it send only if money is still owed.

For example, a parent writes that pay arrives on Friday. The timer is set for the day after.
Nothing else happens until then.

### The flow

```mermaid
sequenceDiagram
    participant Family
    participant Code as Your code
    participant Model
    Family->>Code: I can pay on Friday
    Code->>Model: which day do we look again
    Model-->>Code: a day number
    Code->>Code: save the timer
    Code->>Code: the day comes, read the ledger
    alt the family has paid
        Code->>Code: drop the timer and send nothing
    else money is still owed
        Code->>Family: one reminder
    end
```

### Concepts

- The saved wake up day is a [timer](../glossary.md#c-timer).
- The ledger look before sending is a [gate](../glossary.md#c-gate).

## Run it

```bash
uv run lab self-timers naive
uv run lab self-timers
```

The run prints each timer and each reminder. Add `--case 2` for a second group of families.

## Prove it

There are two fortnights of messages and payments. Code counts reminders sent on a wrong day,
plus reminders that were due and never sent.

| Version | Mistimed reminders |
| --- | --- |
| Ask every day | 25<!-- from: docs/runs/self-timers.json#naive.value --> |
| Timers | 0<!-- from: docs/runs/self-timers.json#pattern.value --> |

Now break it. Open the pattern file and find `still_owes`. Make it always return True. Then run the test:

```bash
uv run pytest tests/promises/test_self_timers.py
```

The test fails, because a family that paid is now chased.

## Stuck points

- Day numbers stand in for dates here. Day 1 is a Monday.
- A model can count days wrong. Print the timers and check them against the messages.

## What to watch for

A timer is only as good as the day the model picked. Show the day to a person when the sum is
large.

This lab runs all days in one go. A real agent needs a clock that wakes it, and a saved file.

## Where to go next

Go to [Send through an outbox](outbox.md). It controls what leaves.
