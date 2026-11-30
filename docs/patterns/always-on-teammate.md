# Run an always-on teammate

## The problem

A nursery room has a day full of small events. A child needs an inhaler later. A staff note
comes twice. A stranger asks for a child.

The first try is an agent with tools. Each event goes to the model, with the day so far. It
cannot wake itself, so timed tasks are told too early or not at all. A repeat note can also
reach the parents twice.

## How it works

<!-- canvas -->
![Run an always-on nursery teammate.](../images/canvas/always-on-teammate.svg)

Step through [Run an always-on nursery teammate](https://canvas.learnwithparam.com/case.html#patterns-always-on/4) one part at a time.
<!-- /canvas -->

This is an always-on agent. One loop holds five parts.

1. An inbox: an event with a seen id is skipped.
2. Timers: the model sets one, and it comes back later as a new event.
3. An outbox rule: one message to the parents for each child and topic.
4. A permission check: only a listed person may collect a child.
5. A trust line: an outside email never gets the door tool.

For example, a note says to wake Leo later. The model sets a timer. When the time comes, the
loop wakes the model, and it tells the staff.

### The flow

```mermaid
sequenceDiagram
    participant Event
    participant Agent as Your agent
    participant Model
    participant Room
    Event->>Agent: a note or a timer
    Agent->>Agent: skip it if seen
    Agent->>Model: the event and the safe tools
    Model-->>Agent: a tool call
    alt the person is not on the list
        Agent->>Room: do not release, ask staff to check
    else the call is allowed
        Agent->>Room: do it
    end
```

### Concepts

- An agent that waits for events and times is an [always-on agent](../glossary.md#c-always-on-agent).
- The pickup list rule is a [permission check](../glossary.md#c-permission-check).
- Later duties come back through a [timer](../glossary.md#c-timer).

## Run it

```bash
uv run lab always-on-teammate naive
uv run lab always-on-teammate
```

The run prints each timer, skip and action. Add `--case 2` for a second day.

## Prove it

There are two days at the nursery. Code counts late or missed duties, wrong or missed pickups,
and wrong or missed parent messages.

| Version | Things that went wrong |
| --- | --- |
| Agent with tools | 5<!-- from: docs/runs/always-on-teammate.json#naive.value --> |
| Five parts on one loop | 0<!-- from: docs/runs/always-on-teammate.json#pattern.value --> |

Now break it. Open the pattern file and find `allowed`. Make it always return True. Then run the test:

```bash
uv run pytest tests/promises/test_always_on_teammate.py
```

The test fails, because a stranger can now collect a child.

## Stuck points

- The model may set no timer for a later duty. The run prints each timer, so look for it.
- Names must match the list. The door tool asks for a first name only.

## What to watch for

This lab keeps the inbox and timers in memory to stay short. The earlier pages show how to keep
them on disk.

A first name is a weak check. A real door needs a photo or a code, and a person.

## Where to go next

Go to [Recover from failures](exception-handling.md). It handles systems that break.
