# Queue events in an inbox

## 1. Hook & Goal

**The problem:** A storage site has sensors on its doors. They send an alert for each thing that happens. The
site must call the manager, text a tenant, or do nothing.

The first try asks the model about each alert as it comes in. The server says yes to the sensor
and holds the alert in [memory](../glossary.md#c-memory). Then the server restarts. The alerts it held are gone. No one
will send them again, because the sensor was told they arrived.

**Your goal:** Run both ways on the same job. Compare this count: wrong or missing messages. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Queue door alerts in an inbox.](../images/canvas/event-inbox.svg)

> **Shows:** how the pattern works in one picture: queue door alerts in an inbox.

<!-- /canvas -->

Each alert goes into an inbox on disk first. Only after that is it safe to say yes to the
sensor. This lab has no real sensor, so it sends no reply.

1. An alert comes in. Code saves it under the id the sensor gave it.
2. A duplicate [event](../glossary.md#c-event) has the same id, so it is not saved twice.
3. A run takes the waiting alerts for one unit, and only a few of them.
4. The model picks one action. The alerts are marked done after the action.

For example, a door opens and a good code follows. The model sees both lines at once. It does
not call the manager about a door that its owner opened.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [inbox](../glossary.md#c-inbox) | A saved list of events waiting for work. An event leaves only when its work is done. | The saved list is an inbox. |
| [duplicate event](../glossary.md#c-duplicate-event) | The same event sent twice. It happens when the sender is not sure you got it. | A resent alert is a duplicate event. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab event-inbox naive
```

Expect: a Measure line that names wrong or missing messages. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 4<!-- from: docs/runs/event-inbox.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab event-inbox
```

Expect: the same two closing lines. The saved total for the pattern is 0<!-- from: docs/runs/event-inbox.json#pattern.value -->.

Watch for the restart in both. Add `--case 2` for an early morning at the same site.

**Fix if stuck:** The pattern uses a new temporary file on each run. Old alerts never mix in. A run groups only what is already waiting. A real system waits a short time first.

### Step 3: Read the numbers

There are two nights of alerts. The server restarts once in each, and some alerts are sent
twice. Code counts messages that should not have gone, plus messages that never did.

| Version | Wrong or missing messages |
| --- | --- |
| Act on each alert | 4<!-- from: docs/runs/event-inbox.json#naive.value --> |
| Inbox first | 0<!-- from: docs/runs/event-inbox.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/event-inbox.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/event-inbox.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `dedupe_key`. Make it return a new random id each time. Then run the test:

```bash
uv run pytest tests/promises/test_event_inbox.py
```

Expect: the test fails, because a resent alert is now saved twice.

**Fix if stuck:** If the test still passes, check that your edit is inside `dedupe_key` in `src/agentic_patterns/patterns/p56_event_inbox.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p56_event_inbox.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p56_event_inbox.py`. The promise test is `tests/promises/test_event_inbox.py`. The saved numbers are in `docs/runs/event-inbox.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** A crash can also hit after the action and before the mark. Then the action runs again. The
[outbox](../glossary.md#c-outbox) pattern deals with that.

This lab handles one worker. Two workers need a way to claim a batch.

**Next:** Go to [Set your own timers](self-timers.md). It wakes the [agent](../glossary.md#c-agent) when no event comes.
