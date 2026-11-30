# Queue events in an inbox

## The problem

A storage site has sensors on its doors. They send an alert for each thing that happens. The
site must call the manager, text a tenant, or do nothing.

The first try asks the model about each alert as it comes in. The server says yes to the sensor
and holds the alert in memory. Then the server restarts. The alerts it held are gone. No one
will send them again, because the sensor was told they arrived.

## How it works

<!-- canvas -->
![Queue door alerts in an inbox.](../images/canvas/event-inbox.svg)

Step through [Queue door alerts in an inbox](https://canvas.learnwithparam.com/case.html#patterns-always-on/1) one part at a time.
<!-- /canvas -->

Each alert goes into an inbox on disk first. Only after that is it safe to say yes to the
sensor. This lab has no real sensor, so it sends no reply.

1. An alert comes in. Code saves it under the id the sensor gave it.
2. A duplicate event has the same id, so it is not saved twice.
3. A run takes the waiting alerts for one unit, and only a few of them.
4. The model picks one action. The alerts are marked done after the action.

For example, a door opens and a good code follows. The model sees both lines at once. It does
not call the manager about a door that its owner opened.

### The flow

```mermaid
sequenceDiagram
    participant Sensor
    participant Code as Your code
    participant Inbox
    participant Model
    Sensor->>Code: alert with an id
    Code->>Inbox: save it once
    Code-->>Sensor: now safe to say got it
    Code->>Inbox: take one unit's alerts
    Code->>Model: pick one action
    alt the server stops before the work is done
        Code->>Inbox: the alerts still wait
    else the action is done
        Code->>Inbox: mark them done
    end
```

### Concepts

- The saved list is an [inbox](../glossary.md#c-inbox).
- A resent alert is a [duplicate event](../glossary.md#c-duplicate-event).

## Run it

```bash
uv run lab event-inbox naive
uv run lab event-inbox
```

Watch for the restart in both. Add `--case 2` for an early morning at the same site.

## Prove it

There are two nights of alerts. The server restarts once in each, and some alerts are sent
twice. Code counts messages that should not have gone, plus messages that never did.

| Version | Wrong or missing messages |
| --- | --- |
| Act on each alert | 4<!-- from: docs/runs/event-inbox.json#naive.value --> |
| Inbox first | 0<!-- from: docs/runs/event-inbox.json#pattern.value --> |

Now break it. Open the pattern file and find `dedupe_key`. Make it return a new random id each time. Then run the test:

```bash
uv run pytest tests/promises/test_event_inbox.py
```

The test fails, because a resent alert is now saved twice.

## Stuck points

- The pattern uses a new temporary file on each run, so old alerts never mix in.
- A run groups only what is already waiting. A real system waits a short time first.

## What to watch for

A crash can also hit after the action and before the mark. Then the action runs again. The
outbox pattern deals with that.

This lab handles one worker. Two workers need a way to claim a batch.

## Where to go next

Go to [Set your own timers](self-timers.md). It wakes the agent when no event comes.
