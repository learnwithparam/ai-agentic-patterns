# Explore before you answer

## 1. Hook & Goal

**The problem:** A cafe made less profit this month. It has four branches and many lines of money in and
out. The owner asks why.

The first try pastes both months into one prompt. It often finds the three big causes. On some
runs it misses a case fully.

**Your goal:** Run both ways on the same job. Compare this count: true causes found. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Explore the books before naming a cause.](../images/canvas/exploration-discovery.svg)

> **Shows:** how the pattern works in one picture: explore the books before naming a cause.

<!-- /canvas -->

This is exploration. The model opens the records a piece at a time.

1. The model first asks for the change in each area.
2. It opens the areas that moved most.
3. Code checks how much of the fall sits in areas that were opened.
4. A report is held back until that share is large enough. This is a tool loop.

For example, the model tries to report after seeing only totals. Code says to open more.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [Exploration](../glossary.md#c-exploration) | Looking at data a piece at a time to find what matters. | Exploration means looking around before you answer. |
| [tool loop](../glossary.md#c-tool-loop) | The model asks for a tool, reads the result, and goes on. | It runs as a tool loop. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab exploration-discovery naive
```

Expect: a Measure line that names true causes found. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 21<!-- from: docs/runs/exploration-discovery.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab exploration-discovery
```

Expect: the same two closing lines. The saved total for the pattern is 24<!-- from: docs/runs/exploration-discovery.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** If you see "No report is sent", the turns ran out. That case counts no causes.

### Step 3: Read the numbers

There are three sets of books with three planted causes each. Each set runs three times. Code
counts causes found, out of 27.

| Version | True causes found |
| --- | --- |
| Paste everything | 21<!-- from: docs/runs/exploration-discovery.json#naive.value --> |
| Explore with tools | 24<!-- from: docs/runs/exploration-discovery.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/exploration-discovery.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/exploration-discovery.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `explained_share`. Make it return `1.0`. Then
run the test:

```bash
uv run pytest tests/promises/test_exploration_discovery.py
```

Expect: the test fails, because a report goes out before the areas were opened.

**Fix if stuck:** If the test still passes, check that your edit is inside `explained_share` in `src/agentic_patterns/patterns/p21_exploration_discovery.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p21_exploration_discovery.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p21_exploration_discovery.py`. The promise test is `tests/promises/test_exploration_discovery.py`. The saved numbers are in `docs/runs/exploration-discovery.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The first try is not steady. On some runs the one big question finds every cause too. Run it more
than once before you trust the gap. In our run each version missed a whole case at least once.

Exploring takes more calls. It helps most when the records are too big to paste.

**Next:** Go to [Recurse into sub-tasks](recursive-agents.md). It lets an [agent](../glossary.md#c-agent) call itself.
