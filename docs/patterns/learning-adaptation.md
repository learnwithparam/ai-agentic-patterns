# Learn from corrections

## The problem

A design studio files its costs under a few headings. The studio has its own habits. For
example, coffee goes under client care, since clients drink it.

The first try files each cost on its own. A person fixes the wrong ones by hand. The model
never hears about the fix, so it makes the same mistake again.

## How it works

<!-- canvas -->
![Learn from corrections.](../images/canvas/learning-adaptation.svg)

Step through [Learn from corrections](https://canvas.learnwithparam.com/case.html#patterns-memory/2) one part at a time.
<!-- /canvas -->

Each correction is saved. The next request shows the saved ones to the model.

1. The model files one cost.
2. If the person files it another way, that is a correction.
3. A guard checks the heading exists, then saves it as memory.

For example, one coffee cost is fixed. The next coffee cost is then shown that fix.

### The flow

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    participant Person
    Code->>Model: the cost and past fixes
    Model-->>Code: a heading
    Code->>Person: show the heading
    alt the person agrees
        Code->>Code: change nothing
    else the person fixes it
        Person-->>Code: the right heading
        Code->>Code: save it if the heading exists
    end
```

### Concepts

- The fix from the person is a [correction](../glossary.md#c-correction).
- The saved fixes are the [memory](../glossary.md#c-memory).
- The check on the heading is a [guard](../glossary.md#c-guard).

## Run it

```bash
uv run lab learning-adaptation naive
uv run lab learning-adaptation
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are two months of costs. Code compares each heading with the studio's own choice. It
counts the matches, out of 20. More is better. In the lab, the saved choice plays the person.

| Version | Filed the studio's way |
| --- | --- |
| No memory | 2<!-- from: docs/runs/learning-adaptation.json#naive.value --> |
| Saved fixes | 7<!-- from: docs/runs/learning-adaptation.json#pattern.value --> |

Now break it. Open the pattern file and find `remember`. Make it save any heading, even a typo. Then run the test:

```bash
uv run pytest tests/promises/test_learning_adaptation.py
```

The test fails, because the typo is now shown to the model as a rule.

## Stuck points

- The first cost of a new kind can still be wrong. There is no fix for it yet.
- A fix helps only when the model sees that two costs are alike.

## What to watch for

The list of fixes grows with each month. Remove old ones when a habit changes. A wrong fix will
also be copied, so let people delete one.

## Where to go next

Go to [Answer from documents](knowledge-retrieval.md). It finds the text to answer from.
