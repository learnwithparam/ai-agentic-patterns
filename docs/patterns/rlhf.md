# Improve from scored feedback

## The problem

An optician sends text reminders. Each must be short, name the visit date and offer a way to
stop. It must not name a health condition.

The first try writes each message once. Some are too long or miss a rule.

## How it works

<!-- canvas -->
![Train a reward model from picked pairs.](../images/canvas/rlhf.svg)
<!-- /canvas -->

This is the shape of reward training, kept very small. Claude is not trained. Its weights
cannot be changed from here.

1. The model writes each practice text in five styles.
2. Code stands in for patients and picks the better text in each pair.
3. A reward model learns from those picks.
4. A policy learns which style the reward model scores well.
5. The real texts are written once, in that style.

For example, short texts keep being picked. The odds of the short style go up.

A guard tests the reward model on picks it has not seen. If it gets too many wrong, the plain
style is used.

### The flow

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    Code->>Model: practice texts in five styles
    Model-->>Code: texts
    Code->>Code: pick the better text in each pair
    Code->>Code: train the reward model
    alt it predicts unseen picks
        Code->>Code: train the style odds
        Code->>Model: write in the best style
    else it does not
        Code->>Model: write in the plain style
    end
```

### Concepts

- A score for a draft is a [reward](../glossary.md#c-reward).
- What learns to give it is the [reward model](../glossary.md#c-reward-model).
- What learns to choose a style is the [policy](../glossary.md#c-policy).
- The test on unseen picks is a [guard](../glossary.md#c-guard).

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
| Write once | 115<!-- from: docs/runs/rlhf.json#naive.value --> |
| Train, then write | 117<!-- from: docs/runs/rlhf.json#pattern.value --> |

The gap is small. It is two checks out of 126. Do not read much into it.

Now break it. Open the pattern file and find `usable`. Make it always say yes. Then run the test:

```bash
uv run pytest tests/promises/test_rlhf.py
```

The test fails, because a reward model that picks wrong can now steer the writing.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- If the guard says no, the practice picks were too few or too mixed. The plain style is used.

## What to watch for

The patients here are checks written in code. So the reward model can only learn what the code
already knows. With real people, you would collect their picks.

Training happens on your machine in under a second. The cost is in the practice texts.

Real reward training changes the weights of a language model. This lab only changes which
instruction is sent.

## Where to go next

Go to [Know what you do not know](reflexive-metacognitive.md). It teaches an agent to say when it does not know.
