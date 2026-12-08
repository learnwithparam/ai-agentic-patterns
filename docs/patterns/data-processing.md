# Compute answers with code

## 1. Hook & Goal

**The problem:** A market stall keeps a long list of sales. The owner asks how much money one item took on one
day.

The first try pastes the whole list and asks the model to add it up. The model has room to show
its working. The reply sounds sure, but the figure is often wrong.

**Your goal:** Run both ways on the same job. Compare this count: correct sales figures. Then break the guard and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Let code add up the sales.](../images/canvas/data-processing.svg)

> **Shows:** how the pattern works in one picture: let code add up the sales.

<!-- /canvas -->

The model only reads the question. It fills in a query. Plain code does the sum.

1. The model turns the question into a query. This is structured output.
2. A guard checks each value is one the stall knows.
3. Code adds up the matching rows.

For example, "card sales on Sunday" becomes a day and a way of paying. The model never sees the
sales.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [query](../glossary.md#c-query) | A small form that says which rows to count. | The form the model fills in is a query. |
| [structured output](../glossary.md#c-structured-output) | A reply in a fixed shape that your code can read. The model fills in the fields. | It is a kind of structured output. |
| [guard](../glossary.md#c-guard) | A check in code that stops a bad step. | The check on its values is a guard. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab data-processing naive
```

Expect: a Measure line that names correct sales figures. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 1<!-- from: docs/runs/data-processing.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab data-processing
```

Expect: the same two closing lines. The saved total for the pattern is 6<!-- from: docs/runs/data-processing.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** A wrong figure here means the query was wrong. Read the printed query. A question the form cannot hold needs a new field in the form.

### Step 3: Read the numbers

There are six questions. Code works out each true figure from the same list. A reply counts only
if it is exact. More is better.

| Version | Correct figures |
| --- | --- |
| Model adds up | 1<!-- from: docs/runs/data-processing.json#naive.value --> |
| Code adds up | 6<!-- from: docs/runs/data-processing.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/data-processing.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/data-processing.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `check_query`. Make it return `None` at once. Then run the test:

```bash
uv run pytest tests/promises/test_data_processing.py
```

Expect: the test fails, because an unknown day is now reported as zero.

**Fix if stuck:** If the test still passes, check that your edit is inside `check_query` in `src/agentic_patterns/patterns/p31_data_processing.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p31_data_processing.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p31_data_processing.py`. The promise test is `tests/promises/test_data_processing.py`. The saved numbers are in `docs/runs/data-processing.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The form limits what people can ask. That is also what keeps it safe. Show the query beside the
figure, so the owner can see what was counted.

**Next:** Go to [Separate events from facts](episodic-semantic-memory.md). It sorts what to keep.
