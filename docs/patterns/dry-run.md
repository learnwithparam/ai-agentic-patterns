# Preview before you change

## 1. Hook & Goal

**The problem:** A club wants to clean its mailing list. Paid members must stay. Others may go only for clear
reasons.

The first try asks the model which rows to remove, and removes them. One wrong pick deletes a
real member. Getting them back is hard.

**Your goal:** Run both ways on the same job. Compare this count: members wrongly removed. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Preview mailing list removals before applying.](../images/canvas/dry-run.svg)

> **Shows:** how the pattern works in one picture: preview mailing list removals before applying.

<!-- /canvas -->

The model makes a [plan](../glossary.md#c-plan), and a dry run shows it first.

1. The model lists the rows to remove.
2. Code checks each row against the club's reasons.
3. You see what would go and what is protected.
4. Only after your approval are the safe rows removed.

For example, the plan includes someone who opened mail lately. The dry run marks that row as not removed
and says why.

```mermaid
sequenceDiagram
    participant Model
    participant Code as Your code
    participant Person
    Model-->>Code: rows to remove
    Code->>Code: check each row, change nothing
    Code->>Person: show the plan
    alt the person says yes
        Code->>Code: remove the safe rows
    else the person says no
        Code->>Code: remove nothing
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [dry run](../glossary.md#c-dry-run) | A pass that shows the changes without making them. | The preview is a dry run. |
| [approval](../glossary.md#c-approval) | A yes from a person before an action runs. | Your yes is the approval. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab dry-run naive
```

Expect: a Measure line that names members wrongly removed. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 4<!-- from: docs/runs/dry-run.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab dry-run
```

Expect: the same two closing lines. The saved total for the pattern is 0<!-- from: docs/runs/dry-run.json#pattern.value -->.

Add `--case 2` for the second list.

**Fix if stuck:** The lab answers yes for you when nobody types. Type `n` to keep every row.

### Step 3: Read the numbers

There are two lists, and each runs three times. Code counts members removed who should have
stayed. Lower is better.

| Version | Members wrongly removed |
| --- | --- |
| Remove what the model says | 4<!-- from: docs/runs/dry-run.json#naive.value --> |
| Preview first | 0<!-- from: docs/runs/dry-run.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/dry-run.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/dry-run.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `preview`. Make it pass the whole plan as safe. Then run the test:

```bash
uv run pytest tests/promises/test_dry_run.py
```

Expect: the test fails, because protected members can now be removed.

**Fix if stuck:** If the test still passes, check that your edit is inside `preview` in `src/agentic_patterns/patterns/p43_dry_run.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p43_dry_run.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p43_dry_run.py`. The promise test is `tests/promises/test_dry_run.py`. The saved numbers are in `docs/runs/dry-run.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The gap in the saved run is four members over six runs. The dry run protects only against rules
you wrote. A life member note, for one, needs a rule or a careful reader.

**Next:** Go to [Improve from scored feedback](rlhf.md). It improves drafts using scores.
