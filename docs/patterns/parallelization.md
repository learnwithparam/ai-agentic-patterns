# Run calls in parallel

## 1. Hook & Goal

**The problem:** A cafe adds a dish to the menu. It needs six short texts: a menu line, a social post,
a [window](../glossary.md#c-window) sign and more.

The first try writes them one after another. Each call waits for the one before it. No text needs
any other text, so the waiting is wasted.

**Your goal:** Run both ways on the same job. Compare this count: seconds spent waiting. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Run separate writing jobs at once.](../images/canvas/parallelization.svg)

> **Shows:** how the pattern works in one picture: run separate writing jobs at once.

<!-- /canvas -->

These are parallel calls. This is also called fan out.

1. Code starts one call for each text at the same time.
2. Code waits for all of them and keeps each under its name.
3. A gate in code checks that no text is empty. An empty one is written again.

For example, the window sign does not wait for the menu line to be done.

```mermaid
sequenceDiagram
    participant Cafe as Your code
    participant Model
    par menu line
        Cafe->>Model: write the menu line
    and window sign
        Cafe->>Model: write the sign
    and email
        Cafe->>Model: write the email
    end
    Model-->>Cafe: the texts
    alt one text is empty
        Cafe->>Model: write that one again
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [Parallel calls](../glossary.md#c-parallel-calls) | Calls that are sent at the same time. You wait for them together. | Parallel calls are calls that wait at the same time. |
| [gate](../glossary.md#c-gate) | A check in code that work must pass. The model cannot talk its way past it. | The empty text check is a gate. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab parallelization naive
```

Expect: a Measure line that names seconds spent waiting. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 21.0<!-- from: docs/runs/parallelization.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab parallelization
```

Expect: the same two closing lines. The saved total for the pattern is 6.5<!-- from: docs/runs/parallelization.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** If you see a rate limit error, your key allows fewer calls at once. Wait and run it again.

### Step 3: Read the numbers

The cafe has three new dishes. Code times each one with a clock. A missing text adds a large charge.

| Version | Seconds spent waiting |
| --- | --- |
| One after another | 21.0<!-- from: docs/runs/parallelization.json#naive.value --> |
| At the same time | 6.5<!-- from: docs/runs/parallelization.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/parallelization.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/parallelization.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `empty_parts`. Make it return an empty list. Then
run the test:

```bash
uv run pytest tests/promises/test_parallelization.py
```

Expect: the test fails, because a dish with a missing text is now published.

**Fix if stuck:** If the test still passes, check that your edit is inside `empty_parts` in `src/agentic_patterns/patterns/p03_parallelization.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p03_parallelization.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p03_parallelization.py`. The promise test is `tests/promises/test_parallelization.py`. The saved numbers are in `docs/runs/parallelization.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** You pay for the same number of calls. You only save time. Your times will differ from
ours, because the network changes.

Use this only when no call needs the result of another.

**Next:** Go to [Review your own draft](reflection.md). It checks one draft before you send it.
