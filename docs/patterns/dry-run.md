# Preview before you change

## The problem

A club wants to clean its mailing list. Paid members must stay. Others may go only for clear
reasons.

The first try asks the model which rows to remove, and removes them. One wrong pick deletes a
real member. Getting them back is hard.

## How it works

<!-- canvas -->
![Preview mailing list removals before applying.](../images/canvas/dry-run.svg)

Step through [Preview mailing list removals before applying](https://canvas.learnwithparam.com/case.html#patterns-safety/5) one part at a time.
<!-- /canvas -->

The model makes a plan, and a dry run shows it first.

1. The model lists the rows to remove.
2. Code checks each row against the club's reasons.
3. You see what would go and what is protected.
4. Only after your approval are the safe rows removed.

For example, the plan includes someone who opened mail lately. The dry run marks that row as not removed
and says why.

### The flow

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

### Concepts

- The preview is a [dry run](../glossary.md#c-dry-run).
- Your yes is the [approval](../glossary.md#c-approval).

## Run it

```bash
uv run lab dry-run naive
uv run lab dry-run
```

Add `--case 2` for the second list.

## Prove it

There are two lists, and each runs three times. Code counts members removed who should have
stayed. Lower is better.

| Version | Members wrongly removed |
| --- | --- |
| Remove what the model says | 4<!-- from: docs/runs/dry-run.json#naive.value --> |
| Preview first | 0<!-- from: docs/runs/dry-run.json#pattern.value --> |

Now break it. Open the pattern file and find `preview`. Make it pass the whole plan as safe. Then run the test:

```bash
uv run pytest tests/promises/test_dry_run.py
```

The test fails, because protected members can now be removed.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- The lab answers yes for you when nobody types. Type `n` to keep every row.

## What to watch for

The gap in the saved run is four members over six runs. The dry run protects only against rules
you wrote. A life member note, for one, needs a rule or a careful reader.

## Where to go next

Go to [Improve from scored feedback](rlhf.md). It improves drafts using scores.
