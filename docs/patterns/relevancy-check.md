# Check retrieved text

## 1. Hook & Goal

**The problem:** A parent asks the school when something happens. A search finds notices with matching words. Some
are for another year group, or about a nearby topic.

The first try hands them all to the model. It can pick a time that belongs to another class.

**Your goal:** Run both ways on the same job. Compare this count: correct replies to parents. Then break the guard and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Check each found notice before answering.](../images/canvas/relevancy-check.svg)

> **Shows:** how the pattern works in one picture: check each found notice before answering.

<!-- /canvas -->

Each found notice is checked on its own before it is used. This is a relevance check.

1. Find the best notices by words.
2. Ask two questions about each one. Is it for this child, and does it answer the question?
3. A guard keeps only those that pass both. The search before it is called retrieval.

For example, a coach time for another year fails the first question. If nothing passes, the
reply is NOT FOUND.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [relevance check](../glossary.md#c-relevance-check) | A test of each found text before you use it. | Checking each notice is a relevance check. |
| [retrieval](../glossary.md#c-retrieval) | Picking the parts of a store that fit a question. | The finding step before it is retrieval. |
| [guard](../glossary.md#c-guard) | A check in code that stops a bad step. | Keeping only passed notices is a guard. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab relevancy-check naive
```

Expect: a Measure line that names correct replies to parents. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 6<!-- from: docs/runs/relevancy-check.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab relevancy-check
```

Expect: the same two closing lines. The saved total for the pattern is 9<!-- from: docs/runs/relevancy-check.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** A good notice can fail the check. Read which ones passed. A newer notice must win over an older one. The code sorts them for that.

### Step 3: Read the numbers

There are three questions. Two of them have no answer on the board for this child. Each question
runs three times. Code checks each reply, out of nine. More is better.

| Version | Correct replies |
| --- | --- |
| Use all matches | 6<!-- from: docs/runs/relevancy-check.json#naive.value --> |
| Check each match | 9<!-- from: docs/runs/relevancy-check.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/relevancy-check.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/relevancy-check.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `passing`. Make it return every notice found. Then run the test:

```bash
uv run pytest tests/promises/test_relevancy_check.py
```

Expect: the test fails, because unchecked notices now reach the answer.

**Fix if stuck:** If the test still passes, check that your edit is inside `passing` in `src/agentic_patterns/patterns/p30_relevancy_check.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p30_relevancy_check.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p30_relevancy_check.py`. The promise test is `tests/promises/test_relevancy_check.py`. The saved numbers are in `docs/runs/relevancy-check.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** One check per notice means more calls and more waiting. In our run the first try missed the same
question each time. It handled the others by itself. Use it when a wrong answer is costly.

**Next:** Go to [Compute answers with code](data-processing.md). Some questions are sums.
