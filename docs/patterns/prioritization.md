# Rank work by rules

## 1. Hook & Goal

**The problem:** A plumber wakes up to a list of messages. The shop has rules with points for each kind of job.
The job with the most points goes first.

The first try gives the model the rules and every message, and asks for the order. The list
looks sensible. Some jobs are in the wrong place, and you must redo the sums to see it.

**Your goal:** Run both ways on the same job. Compare this count: pairs of jobs in the wrong order. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Rank plumber jobs by written rules.](../images/canvas/prioritization.svg)

> **Shows:** how the pattern works in one picture: rank plumber jobs by written rules.

<!-- /canvas -->

Split the reading from the ranking.

1. The model reads each message into plain [facts](../glossary.md#c-fact), as structured output.
2. Code applies the scoring rule to each job.
3. Code sorts by points. On a tie, the older job id goes first.

For example, a message in capital letters is about a loose shower head. The facts show no leak
and no loss of water. It gets few points, however loud it is.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [scoring rule](../glossary.md#c-scoring-rule) | Written points that rank work. The same facts always give the same order. | The points table is a scoring rule. |
| [structured output](../glossary.md#c-structured-output) | A reply in a fixed shape that your code can read. The model fills in the fields. | The facts come back as structured output. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab prioritization naive
```

Expect: a Measure line that names pairs of jobs in the wrong order. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 27<!-- from: docs/runs/prioritization.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab prioritization
```

Expect: the same two closing lines. The saved total for the pattern is 0<!-- from: docs/runs/prioritization.json#pattern.value -->.

The run prints the points for each job. Add `--case 2` for a second morning.

**Fix if stuck:** A job missing from the model's facts drops off the list. Compare the count with your messages. The model may read a past leak as a current one. Check the facts when a rank looks odd.

### Step 3: Read the numbers

There are two mornings of jobs. Code takes every pair of jobs and counts the pairs that are in
the wrong order.

| Version | Pairs of jobs in the wrong order |
| --- | --- |
| Ask for the order | 27<!-- from: docs/runs/prioritization.json#naive.value --> |
| Facts, then rules | 0<!-- from: docs/runs/prioritization.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/prioritization.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/prioritization.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `score`. Make it always return 0. Then run the test:

```bash
uv run pytest tests/promises/test_prioritization.py
```

Expect: the test fails, because the job id now sets the order, not the leak.

**Fix if stuck:** If the test still passes, check that your edit is inside `score` in `src/agentic_patterns/patterns/p20_prioritization.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p20_prioritization.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p20_prioritization.py`. The promise test is `tests/promises/test_prioritization.py`. The saved numbers are in `docs/runs/prioritization.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The rules are only as fair as you write them. A job with low points can wait for ever. The
points for waiting days help, so watch the oldest job.

For a handful of jobs with no sums, one prompt is enough.

**Next:** This is the last pattern on the list. Go back to [Chain prompts](prompt-chaining.md).
