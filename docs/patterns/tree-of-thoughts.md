# Search many reasoning paths

## The problem

A couple seats wedding guests at tables of four. Some pairs must sit apart, and some
must sit together.

The first try asks for the whole seating plan at once. One bad early table cannot be undone. The
plan breaks rules.

## How it works

<!-- canvas -->
![Search several seating plans table by table.](../images/canvas/tree-of-thoughts.svg)

Step through [Search several seating plans table by table](https://canvas.learnwithparam.com/case.html#patterns-reasoning/10) one part at a time.
<!-- /canvas -->

Grow a tree of choices. Each branch is one way to fill the next table.

1. The model offers several choices for the next table.
2. Code counts the broken rules in each partial plan. This count is the gate.
3. Code keeps the best few and drops the rest. This is pruning.
4. At the end, code picks the full plan with the fewest broken rules.

For example, a choice seats two foes together. It scores worse and is dropped.

### The flow

```mermaid
sequenceDiagram
    participant App as Your code
    participant Model
    loop each table
        App->>Model: offer several tables
        Model-->>App: choices
        App->>App: count broken rules
        alt the choice scores well
            App->>App: keep it
        else it scores badly
            App->>App: drop it
        end
    end
```

### Concepts

- [Pruning](../glossary.md#c-pruning) means dropping weak choices early.
- The rule count acts like a [gate](../glossary.md#c-gate).

## Run it

```bash
uv run lab tree-of-thoughts naive
uv run lab tree-of-thoughts
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are three weddings. Code counts broken rules, missing guests and double seats.

| Version | Broken rules |
| --- | --- |
| Whole plan at once | 16<!-- from: docs/runs/tree-of-thoughts.json#naive.value --> |
| Search table by table | 6<!-- from: docs/runs/tree-of-thoughts.json#pattern.value --> |

Now break it. Open the pattern file and find `score`. Make it return `0`. Then
run the test:

```bash
uv run pytest tests/promises/test_tree_of_thoughts.py
```

The test fails, because bad plans look as good as the best ones.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- If a plan still breaks rules, the search kept too few choices to find a better one.

## What to watch for

Search costs many more calls than one request. It does not promise a perfect plan.

For strict rules like these, a normal search in code can do better and costs nothing.

## Where to go next

Go to [Simulate before acting](mental-loop.md). It tries a move in a pretend world first.
