# Correct mistakes from errors

## 1. Hook & Goal

**The problem:** A shop gets a messy price list from a supplier. Each line must become a clean row with
the amount, the unit and the price for one unit.

The first try cleans the whole list in one go and trusts it. Some rows are wrong.

**Your goal:** Run both ways on the same job. Compare this count: price rows fully correct. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Correct failed rows using exact error notes.](../images/canvas/self-correction.svg)

> **Shows:** how the pattern works in one picture: correct failed rows using exact error notes.

<!-- /canvas -->

This is self-correction. Code finds errors that can be proven without the answer.

1. The model cleans all the lines.
2. Code checks each row. The price must be on the line, and the sums must agree.
3. Only the failing rows go back, with the reason.
4. This can happen three times. The last rows are checked too.
5. A row that still fails is held for a person. It is not returned.

For example, packs times size gives a unit price that does not match. The row gets a retry.

```mermaid
sequenceDiagram
    participant Shop as Your code
    participant Model
    Shop->>Model: clean these lines
    Model-->>Shop: rows
    alt a row does not add up
        Shop->>Model: redo these rows only
        Model-->>Shop: new rows
    else all rows add up
        Shop->>Shop: keep the rows
    end
    Shop->>Shop: hold any row that still fails
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [Self-correction](../glossary.md#c-self-correction) | The model fixes its work after a check finds an error. | Self-correction means fixing work after a check finds an error. |
| [retry](../glossary.md#c-retry) | Trying a failed step again. It only helps when the fault can pass. | A retry here covers only the bad rows. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab self-correction naive
```

Expect: a Measure line that names price rows fully correct. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 12<!-- from: docs/runs/self-correction.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab self-correction
```

Expect: the same two closing lines. The saved total for the pattern is 15<!-- from: docs/runs/self-correction.json#pattern.value -->.

Add `--case 2` for the other price list.

**Fix if stuck:** A missing row means it failed each time. The line may be unclear. Show it to a person.

### Step 3: Read the numbers

There are two lists with ten lines each. Code compares every row with the true values.

| Version | Correct rows |
| --- | --- |
| Clean once | 12<!-- from: docs/runs/self-correction.json#naive.value --> |
| Check and redo | 15<!-- from: docs/runs/self-correction.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/self-correction.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/self-correction.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `row_error`. Make it return an empty text. Then
run the test:

```bash
uv run pytest tests/promises/test_self_correction.py
```

Expect: the test fails, because a row with bad sums now passes.

**Fix if stuck:** If the test still passes, check that your edit is inside `row_error` in `src/agentic_patterns/patterns/p17b_self_correction.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p17b_self_correction.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p17b_self_correction.py`. The promise test is `tests/promises/test_self_correction.py`. The saved numbers are in `docs/runs/self-correction.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The check cannot see every error. A row can add up and still read the line wrong. Not
every row is right in our run.

Each round costs one more call.

**Next:** Go to [Break down a problem](problem-decomposition.md). It splits one big job into small ones.
