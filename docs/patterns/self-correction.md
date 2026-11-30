# Correct mistakes from errors

## The problem

A shop gets a messy price list from a supplier. Each line must become a clean row with
the amount, the unit and the price for one unit.

The first try cleans the whole list in one go and trusts it. Some rows are wrong.

## How it works

<!-- canvas -->
![Correct failed rows using exact error notes.](../images/canvas/self-correction.svg)
<!-- /canvas -->

This is self-correction. Code finds errors that can be proven without the answer.

1. The model cleans all the lines.
2. Code checks each row. The price must be on the line, and the sums must agree.
3. Only the failing rows go back, with the reason.
4. This can happen three times. The last rows are checked too.
5. A row that still fails is held for a person. It is not returned.

For example, packs times size gives a unit price that does not match. The row gets a retry.

### The flow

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

### Concepts

- [Self-correction](../glossary.md#c-self-correction) means fixing work after a check finds an error.
- A [retry](../glossary.md#c-retry) here covers only the bad rows.

## Run it

```bash
uv run lab self-correction naive
uv run lab self-correction
```

Add `--case 2` for the other price list.

## Prove it

There are two lists with ten lines each. Code compares every row with the true values.

| Version | Correct rows |
| --- | --- |
| Clean once | 13<!-- from: docs/runs/self-correction.json#naive.value --> |
| Check and redo | 17<!-- from: docs/runs/self-correction.json#pattern.value --> |

Now break it. Open the pattern file and find `row_error`. Make it return an empty text. Then
run the test:

```bash
uv run pytest tests/promises/test_self_correction.py
```

The test fails, because a row with bad sums now passes.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- A missing row means it failed each time. The line may be unclear. Show it to a person.

## What to watch for

The check cannot see every error. A row can add up and still read the line wrong. Not
every row is right in our run.

Each round costs one more call.

## Where to go next

Go to [Break down a problem](problem-decomposition.md). It splits one big job into small ones.
