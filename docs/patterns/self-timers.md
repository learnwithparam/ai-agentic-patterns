# Set your own timers

## 1. Hook & Goal

**The problem:** A dance school has families who have not paid class fees. Some write back with a day when they
will pay. The school wants one reminder, on the right day, and none after payment.

The first try is a daily job. Each day the model reads the whole story and says whom to remind.
It reminds some families again and again, and often too early. It also costs a call every day,
even when nothing is new.

**Your goal:** Run both ways on the same job. Compare this count: mistimed reminders. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Set timers to chase unpaid fees.](../images/canvas/self-timers.svg)

> **Shows:** how the pattern works in one picture: set timers to chase unpaid fees.

<!-- /canvas -->

The model reads each message once and picks a day. Code keeps that day as a timer.

1. At the start, each family has a timer for the default day.
2. A family writes. The model picks the day to look again.
3. Code moves that family's timer to the new day.
4. When a timer comes up, code reads the ledger. This gate lets it send only if money is still owed.

For example, a parent writes that pay arrives on Friday. The timer is set for the day after.
Nothing else happens until then.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [timer](../glossary.md#c-timer) | A saved note that says when to wake up and what for. Code watches the clock. | The saved wake up day is a timer. |
| [gate](../glossary.md#c-gate) | A check in code that work must pass. The model cannot talk its way past it. | The ledger look before sending is a gate. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab self-timers naive
```

Expect: a Measure line that names mistimed reminders. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 25<!-- from: docs/runs/self-timers.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab self-timers
```

Expect: the same two closing lines. The saved total for the pattern is 0<!-- from: docs/runs/self-timers.json#pattern.value -->.

The run prints each timer and each reminder. Add `--case 2` for a second group of families.

**Fix if stuck:** Day numbers stand in for dates here. Day 1 is a Monday. A model can count days wrong. Print the timers and check them against the messages.

### Step 3: Read the numbers

There are two fortnights of messages and payments. Code counts reminders sent on a wrong day,
plus reminders that were due and never sent.

| Version | Mistimed reminders |
| --- | --- |
| Ask every day | 25<!-- from: docs/runs/self-timers.json#naive.value --> |
| Timers | 0<!-- from: docs/runs/self-timers.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/self-timers.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/self-timers.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `still_owes`. Make it always return True. Then run the test:

```bash
uv run pytest tests/promises/test_self_timers.py
```

Expect: the test fails, because a family that paid is now chased.

**Fix if stuck:** If the test still passes, check that your edit is inside `still_owes` in `src/agentic_patterns/patterns/p57_self_timers.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p57_self_timers.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p57_self_timers.py`. The promise test is `tests/promises/test_self_timers.py`. The saved numbers are in `docs/runs/self-timers.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** A timer is only as good as the day the model picked. Show the day to a person when the sum is
large.

This lab runs all days in one go. A real [agent](../glossary.md#c-agent) needs a clock that wakes it, and a saved file.

**Next:** Go to [Send through an outbox](outbox.md). It controls what leaves.
