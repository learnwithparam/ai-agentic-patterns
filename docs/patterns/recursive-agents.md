# Recurse into sub-tasks

## The problem

A workshop builds a garden shed. The shed is made of walls, walls of panels, and panels
of frames. How many screws and nails are needed?

The first try gives every drawing at once and asks for the list. It must multiply down many levels.
A total can slip.

## How it works

<!-- canvas -->
![Recurse through drawings to count shed parts.](../images/canvas/recursive-agents.svg)

Step through [Recurse through drawings to count shed parts](https://canvas.learnwithparam.com/case.html#patterns-reasoning/6) one part at a time.
<!-- /canvas -->

This is recursion. One function reads a drawing, then calls itself for each part inside.

1. The model reads one drawing and lists its direct parts.
2. Code calls the same function for each part that has its own drawing.
3. Code multiplies and adds on the way back.
4. A depth limit and a loop check stop it from going round for ever.

For example, a window names a shutter, and the shutter names a window. Code stops there.

### The flow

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

### Concepts

- [Recursion](../glossary.md#c-recursion) is a function that calls itself.
- A [depth limit](../glossary.md#c-depth-limit) is the lowest level it may go.

## Run it

```bash
uv run lab recursive-agents naive
uv run lab recursive-agents
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are three designs with ten basic parts each. Each design runs three times. Code counts the
exact totals, out of 90.

| Version | Correct totals |
| --- | --- |
| All drawings at once | 85<!-- from: docs/runs/recursive-agents.json#naive.value --> |
| One drawing at a time | 90<!-- from: docs/runs/recursive-agents.json#pattern.value --> |

The first try made 9<!-- from: docs/runs/recursive-agents.json#naive.calls --> model calls. The pattern made 162<!-- from: docs/runs/recursive-agents.json#pattern.calls -->.

Now break it. Open the pattern file and find `may_open`. Make it return `True`. Then
run the test:

```bash
uv run pytest tests/promises/test_recursive_agents.py
```

The test fails, because a part can be opened inside itself again and again.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- A "stopped" line is not an error. A drawing pointed back to one that was already open.

## What to watch for

The gain in our run is small, only five totals. The pattern used many more calls. One big
question is a fair choice for a shed.

Use recursion when the tree is too big or deep for one prompt.

## Where to go next

Go to [Split planning from doing](plan-executor.md). It plans once and then does the work.
