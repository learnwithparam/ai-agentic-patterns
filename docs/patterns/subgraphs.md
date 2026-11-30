# Nest one workflow inside another

## The problem

A credit union checks joint loans. Each person sends a list of pay and debts. Some are paid
weekly, some every two weeks or every quarter.

The first try is one prompt that reads everything and decides. The answer looks tidy. The monthly
figures are often wrong, and the decision rests on them.

## How it works

<!-- canvas -->
![Nest an applicant subgraph in a loan check.](../images/canvas/subgraphs.svg)

Step through [Nest an applicant subgraph in a loan check](https://canvas.learnwithparam.com/case.html#patterns-agents/3) one part at a time.
<!-- /canvas -->

Each person goes through the same small workflow, called a subgraph.

1. The model lists each amount and how often it is paid.
2. Code turns every amount into a monthly figure.
3. Only the name and two totals go back to the parent.
4. The parent applies the lending rule in code.

For example, one person is paid every week. The model only writes the amount and the word week. Code does
the sum.

### The flow

```mermaid
sequenceDiagram
    participant Parent
    participant Sub as Applicant subgraph
    participant Model
    Parent->>Sub: one person and their papers
    Sub->>Model: list amounts as written
    Model-->>Sub: amounts and how often
    Sub->>Sub: convert to monthly totals
    Sub-->>Parent: name and totals only
    alt debts are above the limit
        Parent->>Parent: refuse the loan
    else debts are within the limit
        Parent->>Parent: approve the loan
    end
```

### Concepts

- The work for one person is a [subgraph](../glossary.md#c-subgraph).
- The subgraph keeps its own [state](../glossary.md#c-state).

## Run it

```bash
uv run lab subgraphs naive
uv run lab subgraphs
```

Add `--case 2` for the second loan file.

## Prove it

There are two loan files with two people each. Code checks each monthly figure and each final
decision. The most possible is 10.

| Version | Correct figures and decisions |
| --- | --- |
| One flat prompt | 1<!-- from: docs/runs/subgraphs.json#naive.value --> |
| One subgraph per person | 7<!-- from: docs/runs/subgraphs.json#pattern.value --> |

Now break it. Open the pattern file and find `outputs_only`. Make it return the whole state. Then run the test:

```bash
uv run pytest tests/promises/test_subgraphs.py
```

The test fails, because private working data now leaks into the parent.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- A key error means the model used a word for how often that the code does not know.

## What to watch for

The model can still miss a line or read it wrong. A person should check refused loans. Use a
subgraph when the same steps repeat, or when their data should stay inside.

## Where to go next

Go to [Share a blackboard](blackboard.md). It lets agents share what they find.
