# Check retrieved text

## The problem

A parent asks the school when something happens. A search finds notices with matching words. Some
are for another year group, or about a nearby topic.

The first try hands them all to the model. It can pick a time that belongs to another class.

## How it works

<!-- canvas -->
![Check retrieved text.](../images/canvas/relevancy-check.svg)

Step through [Check retrieved text](https://canvas.learnwithparam.com/case.html#patterns-memory/6) one part at a time.
<!-- /canvas -->

Each found notice is checked on its own before it is used. This is a relevance check.

1. Find the best notices by words.
2. Ask two questions about each one. Is it for this child, and does it answer the question?
3. A guard keeps only those that pass both. The search before it is called retrieval.

For example, a coach time for another year fails the first question. If nothing passes, the
reply is NOT FOUND.

### The flow

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    Code->>Code: find matching notices
    loop each notice
        Code->>Model: is this for the child and the question
        Model-->>Code: yes or no
    end
    alt at least one passes
        Code->>Model: answer from these notices
    else none passes
        Code->>Code: reply NOT FOUND
    end
```

### Concepts

- Checking each notice is a [relevance check](../glossary.md#c-relevance-check).
- The finding step before it is [retrieval](../glossary.md#c-retrieval).
- Keeping only passed notices is a [guard](../glossary.md#c-guard).

## Run it

```bash
uv run lab relevancy-check naive
uv run lab relevancy-check
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are three questions. Two of them have no answer on the board for this child. Each question
runs three times. Code checks each reply, out of nine. More is better.

| Version | Correct replies |
| --- | --- |
| Use all matches | 6<!-- from: docs/runs/relevancy-check.json#naive.value --> |
| Check each match | 9<!-- from: docs/runs/relevancy-check.json#pattern.value --> |

Now break it. Open the pattern file and find `passing`. Make it return every notice found. Then run the test:

```bash
uv run pytest tests/promises/test_relevancy_check.py
```

The test fails, because unchecked notices now reach the answer.

## Stuck points

- A good notice can fail the check. Read which ones passed.
- A newer notice must win over an older one. The code sorts them for that.

## What to watch for

One check per notice means more calls and more waiting. In our run the first try missed the same
question each time. It handled the others by itself. Use it when a wrong answer is costly.

## Where to go next

Go to [Compute answers with code](data-processing.md). Some questions are sums.
