# Search a large tool set

## The problem

A city help line has one tool for each of its many services. A caller needs only one.

The first try sends every tool with every request. The model reads the whole list each time. That
costs many tokens.

## How it works

<!-- canvas -->
![Search a large tool set.](../images/canvas/tool-search.svg)

Step through [Search a large tool set](https://canvas.learnwithparam.com/case.html#patterns-tools/6) one part at a time.
<!-- /canvas -->

The model gets one tool at first, a tool search. It finds tools by their words. Only those are
loaded.

1. The model searches with a few words.
2. Plain code finds the best tools and adds them.
3. A guard runs a tool only if it was loaded.

For example, a dark street light search loads a few tools about lights and streets.

### The flow

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    Code->>Model: the call and a search tool
    Model-->>Code: search words
    Code->>Code: find matching tools
    Code->>Model: the call and these tools
    Model-->>Code: pick a tool
    alt the tool was loaded
        Code->>Code: run it
    else it was not
        Code->>Model: search first
    end
```

### Concepts

- Finding tools by words is [tool search](../glossary.md#c-tool-search).
- Cost is counted in [tokens](../glossary.md#c-token).
- Refusing tools that were not loaded is a [guard](../glossary.md#c-guard).

## Run it

```bash
uv run lab tool-search naive
uv run lab tool-search
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are three calls. Code adds up the tokens used. A wrong action adds a penalty of 10000. Lower
is better. In the saved run no penalty was added, so the gap is tokens alone.

| Version | Tokens plus penalties |
| --- | --- |
| Send every tool | 15307<!-- from: docs/runs/tool-search.json#naive.value --> |
| Search, then load | 4910<!-- from: docs/runs/tool-search.json#pattern.value --> |

Now break it. Open the pattern file and find `may_call`. Make it always return `True`. Then run the test:

```bash
uv run pytest tests/promises/test_tool_search.py
```

The test fails, because a guessed tool now runs without being loaded.

## Stuck points

- If a search finds nothing useful, add the words callers use to the tool text.
- The search adds one more call. A short tool list does not need it.

## What to watch for

The search is now a point of failure. A tool that is never found is never used. Log the searches
that find nothing.

## Where to go next

Go to [Write code that calls tools](code-mode.md). It cuts the number of calls.
