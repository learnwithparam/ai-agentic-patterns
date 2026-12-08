# Share a blackboard

## 1. Hook & Goal

**The problem:** A greenhouse has a fault. One expert reads the water logs, one the climate logs and one the
power logs.

The first try asks each expert once. Each one sees only their own logs. A part that fails because
of another part can get the wrong label.

**Your goal:** Run both ways on the same job. Compare this count: parts labelled correctly. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Diagnose a greenhouse on a shared blackboard.](../images/canvas/blackboard.svg)

> **Shows:** how the pattern works in one picture: diagnose a greenhouse on a shared blackboard.

<!-- /canvas -->

The experts post findings on a shared board. Each one reads the board before posting.

1. Each expert posts a label and a log line for each part.
2. Code accepts a post only if it points at a real log time.
3. Experts read the board and may change a label.
4. The rounds stop when nothing changes, or at a fixed limit.

For example, the water expert sees a pump running too long. Later the board shows a stuck roof vent. The
pump is then a symptom, not the cause.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [blackboard](../glossary.md#c-blackboard) | A shared list where every agent can post and read. | The shared board is a blackboard. |
| [agent](../glossary.md#c-agent) | A model call with its own job and instructions. | Each expert is an agent. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab blackboard naive
```

Expect: a Measure line that names parts labelled correctly. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 13<!-- from: docs/runs/blackboard.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab blackboard
```

Expect: the same two closing lines. The saved total for the pattern is 14<!-- from: docs/runs/blackboard.json#pattern.value -->.

Add `--case 2` for the second fault.

**Fix if stuck:** Experts may still disagree at the last round. The newest accepted label wins.

### Step 3: Read the numbers

There are two faults with nine parts each. Code compares each label with the true one. The
most possible is 18.

| Version | Parts labelled correctly |
| --- | --- |
| Ask each expert once | 13<!-- from: docs/runs/blackboard.json#naive.value --> |
| Shared board | 14<!-- from: docs/runs/blackboard.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/blackboard.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/blackboard.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `accept`. Make it add every post to the board without checks. Then run the test:

```bash
uv run pytest tests/promises/test_blackboard.py
```

Expect: the test fails, because a post with no real evidence now reaches the board.

**Fix if stuck:** If the test still passes, check that your edit is inside `accept` in `src/agentic_patterns/patterns/p36_blackboard.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p36_blackboard.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p36_blackboard.py`. The promise test is `tests/promises/test_blackboard.py`. The saved numbers are in `docs/runs/blackboard.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** Rounds cost several times more calls and tokens. The code checks that a log time exists, not
that it supports the label. Use a board when no single agent sees enough.

**Next:** Go to [Choose the next agent](meta-controller.md). It lets code choose which agent works next.
