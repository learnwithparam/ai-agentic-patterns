# Compute answers with code

## The problem

A market stall keeps a long list of sales. The owner asks how much money one item took on one
day.

The first try pastes the whole list and asks the model to add it up. The model has room to show
its working. The reply sounds sure, but the figure is often wrong.

## How it works

<!-- canvas -->
![Compute answers with code.](../images/canvas/data-processing.svg)

Step through [Compute answers with code](https://canvas.learnwithparam.com/case.html#patterns-memory/7) one part at a time.
<!-- /canvas -->

The model only reads the question. It fills in a query. Plain code does the sum.

1. The model turns the question into a query. This is structured output.
2. A guard checks each value is one the stall knows.
3. Code adds up the matching rows.

For example, "card sales on Sunday" becomes a day and a way of paying. The model never sees the
sales.

### The flow

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    Code->>Model: the question
    Model-->>Code: a query
    alt every value is known
        Code->>Code: add up the rows
        Code->>Code: show the figure
    else a value is made up
        Code->>Code: stop with an error
    end
```

### Concepts

- The form the model fills in is a [query](../glossary.md#c-query).
- It is a kind of [structured output](../glossary.md#c-structured-output).
- The check on its values is a [guard](../glossary.md#c-guard).

## Run it

```bash
uv run lab data-processing naive
uv run lab data-processing
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are six questions. Code works out each true figure from the same list. A reply counts only
if it is exact. More is better.

| Version | Correct figures |
| --- | --- |
| Model adds up | 1<!-- from: docs/runs/data-processing.json#naive.value --> |
| Code adds up | 6<!-- from: docs/runs/data-processing.json#pattern.value --> |

Now break it. Open the pattern file and find `check_query`. Make it return `None` at once. Then run the test:

```bash
uv run pytest tests/promises/test_data_processing.py
```

The test fails, because an unknown day is now reported as zero.

## Stuck points

- A wrong figure here means the query was wrong. Read the printed query.
- A question the form cannot hold needs a new field in the form.

## What to watch for

The form limits what people can ask. That is also what keeps it safe. Show the query beside the
figure, so the owner can see what was counted.

## Where to go next

Go to [Separate events from facts](episodic-semantic-memory.md). It sorts what to keep.
