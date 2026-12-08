# Split work across agents

## 1. Hook & Goal

**The problem:** A tour guide wants a walking tour leaflet. Each stop needs a short block with fixed [facts](../glossary.md#c-fact).
The top line needs the total price of all tickets.

The first try is one agent that writes everything. The leaflet reads well. Some blocks break the
length rule or lose a fact. Nobody sees it until a visitor does.

**Your goal:** Run both ways on the same job. Compare this count: leaflet checks passed. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Split a tour leaflet across writer agents.](../images/canvas/multi-agent.svg)

> **Shows:** how the pattern works in one picture: split a tour leaflet across writer agents.

<!-- /canvas -->

The job is split. Each agent has one small task, and code checks each result.

1. One writer agent gets one stop and writes one block.
2. A gate in code checks length, opening time, price and step access.
3. A bad block goes back to its writer with the problems named.
4. Code adds up the tickets, and an intro agent writes the top line.

For example, a block for the signal tower is too long. Only that writer tries again. The other blocks
stay as they are. If it never passes, the block is left out.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [agent](../glossary.md#c-agent) | A model call with its own job and instructions. | Each writer is an agent with one job. |
| [gate](../glossary.md#c-gate) | A check in code that work must pass. The model cannot talk its way past it. | The block check is a gate. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab multi-agent naive
```

Expect: a Measure line that names leaflet checks passed. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 3<!-- from: docs/runs/multi-agent.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab multi-agent
```

Expect: the same two closing lines. The saved total for the pattern is 9<!-- from: docs/runs/multi-agent.json#pattern.value -->.

Add `--case 2` for the old mill quarter.

**Fix if stuck:** A block may be missing at the end. It never passed, so the code left it out.

### Step 3: Read the numbers

There are two tours. Each stop block that passes every rule earns a point. A right total price
also earns a point. The most possible is 12.

| Version | Leaflet checks passed |
| --- | --- |
| One agent | 3<!-- from: docs/runs/multi-agent.json#naive.value --> |
| One agent per stop | 9<!-- from: docs/runs/multi-agent.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/multi-agent.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/multi-agent.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `stop_problems`. Make it return an empty list. Then run the test:

```bash
uv run pytest tests/promises/test_multi_agent.py
```

Expect: the test fails, because a bad block now joins the leaflet.

**Fix if stuck:** If the test still passes, check that your edit is inside `stop_problems` in `src/agentic_patterns/patterns/p07_multi_agent.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p07_multi_agent.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p07_multi_agent.py`. The promise test is `tests/promises/test_multi_agent.py`. The saved numbers are in `docs/runs/multi-agent.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** This costs many more calls than one prompt. A left out block still leaves a gap, so a person
should read the leaflet. Use many agents when the parts do not depend on each other.

**Next:** Go to [Pass typed messages](inter-agent-communication.md). It shows how agents hand work to each other safely.
