# Share a blackboard

## The problem

A greenhouse has a fault. One expert reads the water logs, one the climate logs and one the
power logs.

The first try asks each expert once. Each one sees only their own logs. A part that fails because
of another part can get the wrong label.

## How it works

<!-- canvas -->
![Diagnose a greenhouse on a shared blackboard.](../images/canvas/blackboard.svg)

Step through [Diagnose a greenhouse on a shared blackboard](https://canvas.learnwithparam.com/case.html#patterns-agents/4) one part at a time.
<!-- /canvas -->

The experts post findings on a shared board. Each one reads the board before posting.

1. Each expert posts a label and a log line for each part.
2. Code accepts a post only if it points at a real log time.
3. Experts read the board and may change a label.
4. The rounds stop when nothing changes, or at a fixed limit.

For example, the water expert sees a pump running too long. Later the board shows a stuck roof vent. The
pump is then a symptom, not the cause.

### The flow

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Expert
    participant Board
    Code->>Expert: your logs and the board
    Expert-->>Code: findings with log times
    alt the post cites no real log line
        Code->>Code: refuse the post
    else the post changes something
        Code->>Board: write the finding
    end
```

### Concepts

- The shared board is a [blackboard](../glossary.md#c-blackboard).
- Each expert is an [agent](../glossary.md#c-agent).

## Run it

```bash
uv run lab blackboard naive
uv run lab blackboard
```

Add `--case 2` for the second fault.

## Prove it

There are two faults with nine parts each. Code compares each label with the true one. The
most possible is 18.

| Version | Parts labelled correctly |
| --- | --- |
| Ask each expert once | 13<!-- from: docs/runs/blackboard.json#naive.value --> |
| Shared board | 14<!-- from: docs/runs/blackboard.json#pattern.value --> |

Now break it. Open the pattern file and find `accept`. Make it add every post to the board without checks. Then run the test:

```bash
uv run pytest tests/promises/test_blackboard.py
```

The test fails, because a post with no real evidence now reaches the board.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- Experts may still disagree at the last round. The newest accepted label wins.

## What to watch for

Rounds cost several times more calls and tokens. The code checks that a log time exists, not
that it supports the label. Use a board when no single agent sees enough.

## Where to go next

Go to [Choose the next agent](meta-controller.md). It lets code choose which agent works next.
