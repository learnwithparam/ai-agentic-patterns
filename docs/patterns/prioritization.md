# Rank work by rules

## The problem

A plumber wakes up to a list of messages. The shop has rules with points for each kind of job.
The job with the most points goes first.

The first try gives the model the rules and every message, and asks for the order. The list
looks sensible. Some jobs are in the wrong place, and you must redo the sums to see it.

## How it works

<!-- canvas -->
![Rank plumber jobs by written rules.](../images/canvas/prioritization.svg)

Step through [Rank plumber jobs by written rules](https://canvas.learnwithparam.com/case.html#patterns-production/4) one part at a time.
<!-- /canvas -->

Split the reading from the ranking.

1. The model reads each message into plain facts, as structured output.
2. Code applies the scoring rule to each job.
3. Code sorts by points. On a tie, the older job id goes first.

For example, a message in capital letters is about a loose shower head. The facts show no leak
and no loss of water. It gets few points, however loud it is.

### The flow

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    Code->>Model: read every message
    Model-->>Code: facts for each job
    alt a job is left out of the facts
        Code->>Code: it drops off the list
    else every job has facts
        Code->>Code: add points and sort
    end
```

### Concepts

- The points table is a [scoring rule](../glossary.md#c-scoring-rule).
- The facts come back as [structured output](../glossary.md#c-structured-output).

## Run it

```bash
uv run lab prioritization naive
uv run lab prioritization
```

The run prints the points for each job. Add `--case 2` for a second morning.

## Prove it

There are two mornings of jobs. Code takes every pair of jobs and counts the pairs that are in
the wrong order.

| Version | Pairs of jobs in the wrong order |
| --- | --- |
| Ask for the order | 27<!-- from: docs/runs/prioritization.json#naive.value --> |
| Facts, then rules | 0<!-- from: docs/runs/prioritization.json#pattern.value --> |

Now break it. Open the pattern file and find `score`. Make it always return 0. Then run the test:

```bash
uv run pytest tests/promises/test_prioritization.py
```

The test fails, because the job id now sets the order, not the leak.

## Stuck points

- A job missing from the model's facts drops off the list. Compare the count with your messages.
- The model may read a past leak as a current one. Check the facts when a rank looks odd.

## What to watch for

The rules are only as fair as you write them. A job with low points can wait for ever. The
points for waiting days help, so watch the oldest job.

For a handful of jobs with no sums, one prompt is enough.

## Where to go next

This is the last pattern on the list. Go back to [Chain prompts](prompt-chaining.md).
