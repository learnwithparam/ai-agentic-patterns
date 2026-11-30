# Evaluate with a gold set

## The problem

A laundrette tags its reviews with a model. Someone sees one wrong tag and edits the prompt.

The first try checks that one review again. It now looks right, so the edit ships. Nobody checks
what else changed.

## How it works

<!-- canvas -->
![Score a prompt change on a gold set.](../images/canvas/evaluation.svg)

Step through [Score a prompt change on a gold set](https://canvas.learnwithparam.com/case.html#patterns-safety/3) one part at a time.
<!-- /canvas -->

Every prompt change is scored on a gold set before it ships. The score is the gate.

1. A person labels a set of reviews once.
2. The old prompt and the new prompt both tag that set.
3. Code counts the matches for each.
4. The new prompt ships only if its score is not lower.

For example, a new line says any mention of money counts as price. A drink price review then looks right.
Reviews about the card reader can now get the wrong tag. The gold set shows it.

### The flow

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    participant Live
    Code->>Model: old prompt on the gold set
    Code->>Model: new prompt on the gold set
    Model-->>Code: tags
    alt the new score is lower
        Code->>Live: keep the old prompt
    else it is the same or higher
        Code->>Live: ship the new prompt
    end
```

### Concepts

- The labelled reviews are the [gold set](../glossary.md#c-gold-set).
- The score rule is a [gate](../glossary.md#c-gate).

## Run it

```bash
uv run lab evaluation naive
uv run lab evaluation
```

Add `--case 2` or `--case 3` for other prompt changes.

## Prove it

There are three proposed changes. After each choice, the shipped prompt tags fresh reviews.
Code counts the right tags across all three. The most possible is 24.

| Version | Reviews tagged right |
| --- | --- |
| Try one example | 14<!-- from: docs/runs/evaluation.json#naive.value --> |
| Score on a gold set | 21<!-- from: docs/runs/evaluation.json#pattern.value --> |

Now break it. Open the pattern file and find `ship_decision`. Make it always say yes. Then run the test:

```bash
uv run pytest tests/promises/test_evaluation.py
```

The test fails, because a worse prompt now ships.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- A score can move between runs. The model does not answer the same way each time.

## What to watch for

A small gold set can miss things. Add each new failure to it. Equal scores let a change ship,
so raise that bar if changes are risky.

## Where to go next

Go to [Hide personal data](anonymization.md). It hides personal data before it leaves your machine.
