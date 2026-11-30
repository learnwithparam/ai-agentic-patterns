# Vote across answers

## The problem

A car rental firm grades damage when a car comes back. The grade decides what the renter
pays.

The first try asks once and sends the grade. Some grades are wrong, and the renter pays for them.

## How it works

<!-- canvas -->
![Vote on car damage before charging anyone.](../images/canvas/ensemble.svg)

Step through [Vote on car damage before charging anyone](https://canvas.learnwithparam.com/case.html#patterns-reasoning/12) one part at a time.
<!-- /canvas -->

This is an ensemble. Several calls grade the same note from different angles.

1. Three calls each follow a different way of checking.
2. Each call gives one grade as its vote.
3. Code sends a grade only when all three agree.
4. If they do not agree, a person decides.

For example, two calls say C and one says B. No charge is sent.

### The flow

```mermaid
sequenceDiagram
    participant Desk as Your code
    participant Model
    par first angle
        Desk->>Model: grade this note
    and second angle
        Desk->>Model: grade this note
    and third angle
        Desk->>Model: grade this note
    end
    Model-->>Desk: three votes
    alt all agree
        Desk->>Desk: send the grade
    else they differ
        Desk->>Desk: ask a person
    end
```

### Concepts

- An [ensemble](../glossary.md#c-ensemble) is a group of calls on one question.
- A [vote](../glossary.md#c-vote) is one answer from that group.

## Run it

```bash
uv run lab ensemble naive
uv run lab ensemble
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are twelve returns. Code counts wrong grades sent out. A held case is not counted as wrong.

| Version | Wrong grades sent |
| --- | --- |
| One grader | 4<!-- from: docs/runs/ensemble.json#naive.value --> |
| Three votes | 2<!-- from: docs/runs/ensemble.json#pattern.value --> |

Now break it. Open the pattern file and find `winner`. Make it return the first vote. Then
run the test:

```bash
uv run pytest tests/promises/test_ensemble.py
```

The test fails, because a split vote now charges the renter.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- Many "ask a person" results mean the rules are unclear. Make the rules sharper.

## What to watch for

It costs three times the calls. Held cases need staff time, which our score does not count.

Calls from one model often share the same blind spot. Then they agree and are all wrong.

## Where to go next

Go to [Manage conversation memory](memory-management.md). It decides what to keep from a long chat.
