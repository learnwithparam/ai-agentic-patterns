# Run an always-on teammate

## 1. Hook & Goal

**The problem:** A nursery room has a day full of small [events](../glossary.md#c-event). A child needs an inhaler later. A staff note
comes twice. A stranger asks for a child.

The first try is an [agent](../glossary.md#c-agent) with [tools](../glossary.md#c-tool). Each event goes to the model, with the day so far. It
cannot wake itself, so timed tasks are told too early or not at all. A repeat note can also
reach the parents twice.

**Your goal:** Run both ways on the same job. Compare this count: things that went wrong. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Run an always-on nursery teammate.](../images/canvas/always-on-teammate.svg)

> **Shows:** how the pattern works in one picture: run an always-on nursery teammate.

<!-- /canvas -->

This is an always-on agent. One loop holds five parts.

1. An [inbox](../glossary.md#c-inbox): an event with a seen id is skipped.
2. Timers: the model sets one, and it comes back later as a new event.
3. An [outbox](../glossary.md#c-outbox) rule: one message to the parents for each child and topic.
4. A permission check: only a listed person may collect a child.
5. A trust line: an outside email never gets the door tool.

For example, a note says to wake Leo later. The model sets a timer. When the time comes, the
loop wakes the model, and it tells the staff.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [always-on agent](../glossary.md#c-always-on-agent) | An agent that waits for events and clock times. No one has to start it. | An agent that waits for events and times is an always-on agent. |
| [permission check](../glossary.md#c-permission-check) | A rule in code that runs before an action. The model cannot skip it. | The pickup list rule is a permission check. |
| [timer](../glossary.md#c-timer) | A saved note that says when to wake up and what for. Code watches the clock. | Later duties come back through a timer. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab always-on-teammate naive
```

Expect: a Measure line that names things that went wrong. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 5<!-- from: docs/runs/always-on-teammate.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab always-on-teammate
```

Expect: the same two closing lines. The saved total for the pattern is 0<!-- from: docs/runs/always-on-teammate.json#pattern.value -->.

The run prints each timer, skip and action. Add `--case 2` for a second day.

**Fix if stuck:** The model may set no timer for a later duty. The run prints each timer, so look for it. Names must match the list. The door tool asks for a first name only.

### Step 3: Read the numbers

There are two days at the nursery. Code counts late or missed duties, wrong or missed pickups,
and wrong or missed parent messages.

| Version | Things that went wrong |
| --- | --- |
| Agent with tools | 5<!-- from: docs/runs/always-on-teammate.json#naive.value --> |
| Five parts on one loop | 0<!-- from: docs/runs/always-on-teammate.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/always-on-teammate.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/always-on-teammate.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `allowed`. Make it always return True. Then run the test:

```bash
uv run pytest tests/promises/test_always_on_teammate.py
```

Expect: the test fails, because a stranger can now collect a child.

**Fix if stuck:** If the test still passes, check that your edit is inside `allowed` in `src/agentic_patterns/patterns/p61_always_on_teammate.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p61_always_on_teammate.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p61_always_on_teammate.py`. The promise test is `tests/promises/test_always_on_teammate.py`. The saved numbers are in `docs/runs/always-on-teammate.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** This lab keeps the inbox and timers in [memory](../glossary.md#c-memory) to stay short. The earlier pages show how to keep
them on disk.

A first name is a weak check. A real door needs a photo or a code, and a person.

**Next:** Go to [Recover from failures](exception-handling.md). It handles systems that break.
