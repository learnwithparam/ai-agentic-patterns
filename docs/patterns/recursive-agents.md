# Recurse into sub-tasks

## 1. Hook & Goal

**The problem:** A workshop builds a garden shed. The shed is made of walls, walls of panels, and panels
of frames. How many screws and nails are needed?

The first try gives every drawing at once and asks for the list. It must multiply down many levels.
A total can slip.

**Your goal:** Run both ways on the same job. Compare this count: part totals that are right. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Recurse through drawings to count shed parts.](../images/canvas/recursive-agents.svg)

> **Shows:** how the pattern works in one picture: recurse through drawings to count shed parts.

<!-- /canvas -->

This is recursion. One function reads a drawing, then calls itself for each part inside.

1. The model reads one drawing and lists its direct parts.
2. Code calls the same function for each part that has its own drawing.
3. Code multiplies and adds on the way back.
4. A depth limit and a loop check stop it from going round for ever.

For example, a [window](../glossary.md#c-window) names a shutter, and the shutter names a window. Code stops there.

```mermaid
sequenceDiagram
    participant Shop as Your code
    participant Model
    Shop->>Model: what is inside this part
    Model-->>Shop: direct parts
    alt the part is new
        Shop->>Shop: open it the same way
    else it is already open or too deep
        Shop->>Shop: stop here
    end
    Shop->>Shop: multiply and add
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [Recursion](../glossary.md#c-recursion) | A function that calls itself on a smaller part. | Recursion is a function that calls itself. |
| [depth limit](../glossary.md#c-depth-limit) | The most levels that a loop of calls may go down. | A depth limit is the lowest level it may go. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab recursive-agents naive
```

Expect: a Measure line that names part totals that are right. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 85<!-- from: docs/runs/recursive-agents.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab recursive-agents
```

Expect: the same two closing lines. The saved total for the pattern is 90<!-- from: docs/runs/recursive-agents.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** A "stopped" line is not an error. A drawing pointed back to one that was already open.

### Step 3: Read the numbers

There are three designs with ten basic parts each. Each design runs three times. Code counts the
exact totals, out of 90.

| Version | Correct totals |
| --- | --- |
| All drawings at once | 85<!-- from: docs/runs/recursive-agents.json#naive.value --> |
| One drawing at a time | 90<!-- from: docs/runs/recursive-agents.json#pattern.value --> |

The first try made 9<!-- from: docs/runs/recursive-agents.json#naive.calls --> model calls. The pattern made 162<!-- from: docs/runs/recursive-agents.json#pattern.calls -->.

Expect: the two numbers in the table are the totals saved in `docs/runs/recursive-agents.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/recursive-agents.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `may_open`. Make it return `True`. Then
run the test:

```bash
uv run pytest tests/promises/test_recursive_agents.py
```

Expect: the test fails, because a part can be opened inside itself again and again.

**Fix if stuck:** If the test still passes, check that your edit is inside `may_open` in `src/agentic_patterns/patterns/p27_recursive_agents.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p27_recursive_agents.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p27_recursive_agents.py`. The promise test is `tests/promises/test_recursive_agents.py`. The saved numbers are in `docs/runs/recursive-agents.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The gain in our run is small, only five totals. The pattern used many more calls. One big
question is a fair choice for a shed.

Use recursion when the tree is too big or deep for one prompt.

**Next:** Go to [Split planning from doing](plan-executor.md). It [plans](../glossary.md#c-plan) once and then does the work.
