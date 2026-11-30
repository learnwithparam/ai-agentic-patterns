# Improve from scored feedback

## The problem

An optician sends text reminders. Each must be short, name the visit date and offer a way to
stop. It must not name a health condition.

The first try writes each message once. Some are too long or miss a rule.

## How it works

<!-- canvas -->
![Improve optician reminders from code scores.](../images/canvas/rlhf.svg)

Step through [Improve optician reminders from code scores](https://canvas.learnwithparam.com/case.html#patterns-safety/6) one part at a time.
<!-- /canvas -->

This pattern borrows an idea from reward training. It does not train any model. Code scores
each draft and feeds the score back. Each check acts as a gate.

1. The model writes a draft.
2. Code gives a reward from a list of checks.
3. Failed checks go back as plain advice.
4. The best draft is kept, and full-mark drafts become examples.

For example, a draft is too long. Code asks the model to delete some words. A worse new draft never
replaces a better old one.

### The flow

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    Code->>Model: write a reminder
    Model-->>Code: draft
    Code->>Code: score it
    alt some checks fail
        Code->>Model: name the failures and try again
    else all checks pass
        Code->>Code: keep it as an example
    end
```

### Concepts

- The score is the [reward](../glossary.md#c-reward).
- Each check acts like a [gate](../glossary.md#c-gate).

## Run it

```bash
uv run lab rlhf naive
uv run lab rlhf
```

Add `--case 2` for the second patient list.

## Prove it

There are six patients and seven checks for each. Each patient runs three times. Code adds the
checks passed by the messages sent. The most possible is 126.

| Version | Reminder checks passed |
| --- | --- |
| Write once | 118<!-- from: docs/runs/rlhf.json#naive.value --> |
| Score and retry | 120<!-- from: docs/runs/rlhf.json#pattern.value --> |

Now break it. Open the pattern file and find `keep_best`. Make it always take the new draft. Then run the test:

```bash
uv run pytest tests/promises/test_rlhf.py
```

The test fails, because a worse draft can now replace a better one.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- A message can still fail a check after the last round. The best one is sent anyway.

## What to watch for

The gain in the saved run is only two checks. The same score guides the drafts and measures them,
so it cannot show what patients like. Ask real people for that.

## Where to go next

Go to [Know what you do not know](reflexive-metacognitive.md). It teaches an agent to say when it does not know.
