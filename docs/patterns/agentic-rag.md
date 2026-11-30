# Search until the answer is found

## The problem

A shop gets questions about warranty cover. The product sheet points to a cover plan. The plan
points to another note, which holds the real number of years.

The first try searches once with the question. It gets the sheet, but not the last note. The
answer is then a guess or the wrong figure.

## How it works

<!-- canvas -->
![Search until the answer is found.](../images/canvas/agentic-rag.svg)

Step through [Search until the answer is found](https://canvas.learnwithparam.com/case.html#patterns-memory/4) one part at a time.
<!-- /canvas -->

The model gets a search tool. It reads each result and decides what to search next. This is an
agent loop.

1. The model asks to search.
2. Your code runs the search and sends back the text.
3. A guard refuses repeat searches and stops at a budget.

For example, the first search finds the plan name. The second search uses that name.

### The flow

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    Code->>Model: the question and a search tool
    Model-->>Code: search for the product
    Code-->>Model: product sheet
    Model-->>Code: search for the plan
    alt the search is new and within the limit
        Code-->>Model: the matching files
    else it repeats or the limit is used up
        Code-->>Model: no more searches
    end
    Model-->>Code: years of cover
```

### Concepts

- The search is a [tool](../glossary.md#c-tool).
- Asking, reading and asking again is an [agent loop](../glossary.md#c-agent-loop).
- The limit on searches is a [budget](../glossary.md#c-budget).

## Run it

```bash
uv run lab agentic-rag naive
uv run lab agentic-rag
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are three questions. Code reads the first number in each answer. It compares it with the
true number of years. More is better.

| Version | Correct answers |
| --- | --- |
| One search | 0<!-- from: docs/runs/agentic-rag.json#naive.value --> |
| Search in a loop | 3<!-- from: docs/runs/agentic-rag.json#pattern.value --> |

Now break it. Open the pattern file and find `may_search`. Make it always return `True`. Then run the test:

```bash
uv run pytest tests/promises/test_agentic_rag.py
```

The test fails, because a repeated search now runs again.

## Stuck points

- The model may stop too early. Read the printed searches to see where it stopped.
- An answer that starts with another number is counted as wrong. Ask for the years first.

## What to watch for

Each search costs one more call. Use a loop only when one search is not enough. Always set a
limit, or a confused model can search for ever.

## Where to go next

Go to [Rewrite vague questions](query-rewriter.md). It fixes the search words.
