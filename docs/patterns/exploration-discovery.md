# Explore before you answer

## The problem

A cafe made less profit this month. It has four branches and many lines of money in and
out. The owner asks why.

The first try pastes both months into one prompt. It often finds the three big causes. On some
runs it misses a case fully.

## How it works

<!-- canvas -->
![Explore the books before naming a cause.](../images/canvas/exploration-discovery.svg)

Step through [Explore the books before naming a cause](https://canvas.learnwithparam.com/case.html#patterns-reasoning/5) one part at a time.
<!-- /canvas -->

This is exploration. The model opens the records a piece at a time.

1. The model first asks for the change in each area.
2. It opens the areas that moved most.
3. Code checks how much of the fall sits in areas that were opened.
4. A report is held back until that share is large enough. This is a tool loop.

For example, the model tries to report after seeing only totals. Code says to open more.

### The flow

```mermaid
sequenceDiagram
    participant Cafe as Your code
    participant Model
    Model->>Cafe: show the totals
    Cafe-->>Model: change by area
    Model->>Cafe: open this area
    Cafe-->>Model: its lines
    alt most of the fall is not yet seen
        Cafe->>Model: open more areas
    else enough is seen
        Model-->>Cafe: three causes
    end
```

### Concepts

- [Exploration](../glossary.md#c-exploration) means looking around before you answer.
- It runs as a [tool loop](../glossary.md#c-tool-loop).

## Run it

```bash
uv run lab exploration-discovery naive
uv run lab exploration-discovery
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are three sets of books with three planted causes each. Each set runs three times. Code
counts causes found, out of 27.

| Version | True causes found |
| --- | --- |
| Paste everything | 21<!-- from: docs/runs/exploration-discovery.json#naive.value --> |
| Explore with tools | 24<!-- from: docs/runs/exploration-discovery.json#pattern.value --> |

Now break it. Open the pattern file and find `explained_share`. Make it return `1.0`. Then
run the test:

```bash
uv run pytest tests/promises/test_exploration_discovery.py
```

The test fails, because a report goes out before the areas were opened.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- If you see "No report is sent", the turns ran out. That case counts no causes.

## What to watch for

The first try is not steady. On some runs the one big question finds every cause too. Run it more
than once before you trust the gap. In our run each version missed a whole case at least once.

Exploring takes more calls. It helps most when the records are too big to paste.

## Where to go next

Go to [Recurse into sub-tasks](recursive-agents.md). It lets an agent call itself.
