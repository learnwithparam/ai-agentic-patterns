# Recover from failures

## 1. Hook & Goal

**The problem:** A care home books taxis for its residents. The booking system is flaky. Sometimes it is busy.
Sometimes it books the car and then the reply is lost. Some requests it can never take.

The first try asks up to three times, whatever went wrong. A lost reply leads to a second car.
A wheelchair request fails three times at a firm with no such car.

**Your goal:** Run both ways on the same job. Compare this count: riders handled right. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Recover taxi bookings from failures.](../images/canvas/exception-handling.svg)

> **Shows:** how the pattern works in one picture: recover taxi bookings from failures.

<!-- /canvas -->

The model only reads each request. Code handles each kind of failure its own way.

1. Busy: use a retry. The fault will pass.
2. Lost reply: look first. Book again only if no car is there.
3. This firm cannot: use a fallback and ask the next firm.
4. No firm can: pass the rider to a person.

For example, the reply for Rosa is lost. The code asks the firm if her car exists. It does, so
the code stops there.

```mermaid
sequenceDiagram
    participant Code as Your code
    participant City as First firm
    participant Other as Second firm
    participant Person
    Code->>City: book a car
    alt the reply is lost
        Code->>City: is it already booked
        City-->>Code: yes, stop here
    else this firm cannot do it
        Code->>Other: book a car
    else the address is not found
        Code->>Person: please take this one
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [retry](../glossary.md#c-retry) | Trying a failed step again. It only helps when the fault can pass. | Asking again after a passing fault is a retry. |
| [fallback](../glossary.md#c-fallback) | A second way to do a job when the first way cannot. | Asking the second firm is a fallback. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab exception-handling naive
```

Expect: a Measure line that names riders handled right. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 4<!-- from: docs/runs/exception-handling.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab exception-handling
```

Expect: the same two closing lines. The saved total for the pattern is 10<!-- from: docs/runs/exception-handling.json#pattern.value -->.

The run prints each failure and what the code did. Try `--case 2` and `--case 3`.

**Fix if stuck:** Your own system may not say which kind of failure it was. Then treat it as unknown. An unknown failure should go to a person, not into a loop.

### Step 3: Read the numbers

There are ten rides across three mornings. A ride is right with one correct car. If no car can
come, it is right when a person is told.

| Version | Riders handled right |
| --- | --- |
| Try three times | 4<!-- from: docs/runs/exception-handling.json#naive.value --> |
| Handle each failure | 10<!-- from: docs/runs/exception-handling.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/exception-handling.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/exception-handling.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `already_booked`. Make it always return False. Then run the test:

```bash
uv run pytest tests/promises/test_exception_handling.py
```

Expect: the test fails, because a lost reply now books two cars.

**Fix if stuck:** If the test still passes, check that your edit is inside `already_booked` in `src/agentic_patterns/patterns/p12_exception_handling.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p12_exception_handling.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p12_exception_handling.py`. The promise test is `tests/promises/test_exception_handling.py`. The saved numbers are in `docs/runs/exception-handling.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The look before booking needs a system that can answer it. If yours cannot, send a [message key](../glossary.md#c-message-key)
with the booking.

This lab retries at once. A real system should wait a little longer each time.

**Next:** Go to [Cut model cost](resource-optimization.md). It spends less on each job.
