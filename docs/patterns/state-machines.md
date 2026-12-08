# Control flow with states

## 1. Hook & Goal

**The problem:** A garage tracks each car from booking to pickup. People send short messages. Some are
news, and some are wishes or orders to skip a step.

The first try lets the model keep track. It reads the rules and names the next [state](../glossary.md#c-state). One early
miss can leave every later answer wrong.

**Your goal:** Run both ways on the same job. Compare this count: messages that left the car in the right state. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Control each repair job with a state table.](../images/canvas/state-machines.svg)

> **Shows:** how the pattern works in one picture: control each repair job with a state table.

<!-- /canvas -->

This is a state machine. A table in code lists every allowed move.

1. The model reads one message and names one event, or nothing.
2. Code looks up the current state and that event in the table.
3. The car moves only when the right person reported it.

For example, a customer says payment is done. Only the office may report that.

```mermaid
sequenceDiagram
    participant Garage as Your code
    participant Model
    Garage->>Model: what really happened
    Model-->>Garage: event name
    alt the table allows it
        Garage->>Garage: move the car
    else wrong order or wrong person
        Garage->>Garage: stay where it is
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [state machine](../glossary.md#c-state-machine) | A set of states and the only moves between them. | A state machine is a fixed set of states and moves. |
| [event](../glossary.md#c-event) | Something that happened once, on one day. | An event is something that really happened. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab state-machines naive
```

Expect: a Measure line that names messages that left the car in the right state. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 17<!-- from: docs/runs/state-machines.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab state-machines
```

Expect: the same two closing lines. The saved total for the pattern is 27<!-- from: docs/runs/state-machines.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** If a car does not move, check who sent the message. The table may not allow that person.

### Step 3: Read the numbers

Three cars send 27 messages. Code checks the state after each one.

| Version | Messages with the right state |
| --- | --- |
| The model keeps the state | 17<!-- from: docs/runs/state-machines.json#naive.value --> |
| A table keeps the state | 27<!-- from: docs/runs/state-machines.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/state-machines.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/state-machines.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `next_state`. Make it return the target of the event, no matter who sent it. Then
run the test:

```bash
uv run pytest tests/promises/test_state_machines.py
```

Expect: the test fails, because a customer can now confirm their own payment.

**Fix if stuck:** If the test still passes, check that your edit is inside `next_state` in `src/agentic_patterns/patterns/p26_state_machines.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p26_state_machines.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p26_state_machines.py`. The promise test is `tests/promises/test_state_machines.py`. The saved numbers are in `docs/runs/state-machines.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** Much of the gap in our saved run comes from one car. On the other cars both versions did
about as well.

The model can still name the wrong event. The table only stops moves it does not list.

**Next:** Go to [Set checkable goals](goal-setting.md). It turns wishes into checks.
