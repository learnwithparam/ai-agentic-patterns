# Vote across answers

## 1. Hook & Goal

**The problem:** A car rental firm grades damage when a car comes back. The grade decides what the renter
pays.

The first try asks once and sends the grade. Some grades are wrong, and the renter pays for them.

**Your goal:** Run both ways on the same job. Compare this count: wrong grades sent to the renter. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Vote on car damage before charging anyone.](../images/canvas/ensemble.svg)

> **Shows:** how the pattern works in one picture: vote on car damage before charging anyone.

<!-- /canvas -->

This is an ensemble. Several calls grade the same note from different angles.

1. Three calls each follow a different way of checking.
2. Each call gives one grade as its vote.
3. Code sends a grade only when all three agree.
4. If they do not agree, a person decides.

For example, two calls say C and one says B. No charge is sent.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [ensemble](../glossary.md#c-ensemble) | Many tries at one job. Code then picks one answer from them. | An ensemble is a group of calls on one question. |
| [vote](../glossary.md#c-vote) | One answer that is counted with the others. | A vote is one answer from that group. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab ensemble naive
```

Expect: a Measure line that names wrong grades sent to the renter. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 4<!-- from: docs/runs/ensemble.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab ensemble
```

Expect: the same two closing lines. The saved total for the pattern is 2<!-- from: docs/runs/ensemble.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** Many "ask a person" results mean the rules are unclear. Make the rules sharper.

### Step 3: Read the numbers

There are twelve returns. Code counts wrong grades sent out. A held case is not counted as wrong.

| Version | Wrong grades sent |
| --- | --- |
| One grader | 4<!-- from: docs/runs/ensemble.json#naive.value --> |
| Three votes | 2<!-- from: docs/runs/ensemble.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/ensemble.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/ensemble.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `winner`. Make it return the first vote. Then
run the test:

```bash
uv run pytest tests/promises/test_ensemble.py
```

Expect: the test fails, because a split vote now charges the renter.

**Fix if stuck:** If the test still passes, check that your edit is inside `winner` in `src/agentic_patterns/patterns/p42_ensemble.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p42_ensemble.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p42_ensemble.py`. The promise test is `tests/promises/test_ensemble.py`. The saved numbers are in `docs/runs/ensemble.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** It costs three times the calls. Held cases need staff time, which our score does not count.

Calls from one model often share the same blind spot. Then they agree and are all wrong.

**Next:** Go to [Manage conversation memory](memory-management.md). It decides what to keep from a long chat.
