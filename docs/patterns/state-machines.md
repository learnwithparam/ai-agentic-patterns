# Control flow with states

## The problem

A garage tracks each car from booking to pickup. People send short messages. Some are
news, and some are wishes or orders to skip a step.

The first try lets the model keep track. It reads the rules and names the next state. One early
miss can leave every later answer wrong.

## How it works

<!-- canvas -->
![Control each repair job with a state table.](../images/canvas/state-machines.svg)

Step through [Control each repair job with a state table](https://canvas.learnwithparam.com/case.html#patterns-foundations/9) one part at a time.
<!-- /canvas -->

This is a state machine. A table in code lists every allowed move.

1. The model reads one message and names one event, or nothing.
2. Code looks up the current state and that event in the table.
3. The car moves only when the right person reported it.

For example, a customer says payment is done. Only the office may report that.

### The flow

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

### Concepts

- A [state machine](../glossary.md#c-state-machine) is a fixed set of states and moves.
- An [event](../glossary.md#c-event) is something that really happened.

## Run it

```bash
uv run lab state-machines naive
uv run lab state-machines
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

Three cars send 27 messages. Code checks the state after each one.

| Version | Messages with the right state |
| --- | --- |
| The model keeps the state | 17<!-- from: docs/runs/state-machines.json#naive.value --> |
| A table keeps the state | 27<!-- from: docs/runs/state-machines.json#pattern.value --> |

Now break it. Open the pattern file and find `next_state`. Make it return the target of the event, no matter who sent it. Then
run the test:

```bash
uv run pytest tests/promises/test_state_machines.py
```

The test fails, because a customer can now confirm their own payment.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- If a car does not move, check who sent the message. The table may not allow that person.

## What to watch for

Much of the gap in our saved run comes from one car. On the other cars both versions did
about as well.

The model can still name the wrong event. The table only stops moves it does not list.

## Where to go next

Go to [Set checkable goals](goal-setting.md). It turns wishes into checks.
