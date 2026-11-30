# Split work across agents

## The problem

A tour guide wants a walking tour leaflet. Each stop needs a short block with fixed facts.
The top line needs the total price of all tickets.

The first try is one agent that writes everything. The leaflet reads well. Some blocks break the
length rule or lose a fact. Nobody sees it until a visitor does.

## How it works

<!-- canvas -->
![Split a tour leaflet across writer agents.](../images/canvas/multi-agent.svg)

Step through [Split a tour leaflet across writer agents](https://canvas.learnwithparam.com/case.html#patterns-agents/1) one part at a time.
<!-- /canvas -->

The job is split. Each agent has one small task, and code checks each result.

1. One writer agent gets one stop and writes one block.
2. A gate in code checks length, opening time, price and step access.
3. A bad block goes back to its writer with the problems named.
4. Code adds up the tickets, and an intro agent writes the top line.

For example, a block for the signal tower is too long. Only that writer tries again. The other blocks
stay as they are. If it never passes, the block is left out.

### The flow

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Writer
    participant Intro
    Code->>Writer: facts for one stop
    Writer-->>Code: one block
    alt the block breaks a rule
        Code->>Writer: name the problems and try again
    else it still fails on the last try
        Code->>Code: leave the block out
    end
    Code->>Intro: the total price
    Intro-->>Code: top line
```

### Concepts

- Each writer is an [agent](../glossary.md#c-agent) with one job.
- The block check is a [gate](../glossary.md#c-gate).

## Run it

```bash
uv run lab multi-agent naive
uv run lab multi-agent
```

Add `--case 2` for the old mill quarter.

## Prove it

There are two tours. Each stop block that passes every rule earns a point. A right total price
also earns a point. The most possible is 12.

| Version | Leaflet checks passed |
| --- | --- |
| One agent | 3<!-- from: docs/runs/multi-agent.json#naive.value --> |
| One agent per stop | 9<!-- from: docs/runs/multi-agent.json#pattern.value --> |

Now break it. Open the pattern file and find `stop_problems`. Make it return an empty list. Then run the test:

```bash
uv run pytest tests/promises/test_multi_agent.py
```

The test fails, because a bad block now joins the leaflet.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- A block may be missing at the end. It never passed, so the code left it out.

## What to watch for

This costs many more calls than one prompt. A left out block still leaves a gap, so a person
should read the leaflet. Use many agents when the parts do not depend on each other.

## Where to go next

Go to [Pass typed messages](inter-agent-communication.md). It shows how agents hand work to each other safely.
