# Improve from scored feedback

## 1. Hook & Goal

**The problem:** An optician sends text reminders. Each must be short, name the visit date and offer a way to
stop. It must not name a health condition.

The first try writes each message once. Some are too long or miss a rule.

**Your goal:** Run both ways on the same job. Compare this count: reminder checks passed. Then break the guard and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Train a reward model from picked pairs.](../images/canvas/rlhf.svg)

> **Shows:** how the pattern works in one picture: train a reward model from picked pairs.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [reward](../glossary.md#c-reward) | A score that says how good a draft is. | A score for a draft is a reward. |
| [reward model](../glossary.md#c-reward-model) | A small model that learns to score drafts from picked pairs. | What learns to give it is the reward model. |
| [policy](../glossary.md#c-policy) | The odds for each choice, which change as scores come in. | What learns to choose a style is the policy. |
| [guard](../glossary.md#c-guard) | A check in code that stops a bad step. | The test on unseen picks is a guard. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab rlhf naive
```

Expect: a Measure line that names reminder checks passed. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 115<!-- from: docs/runs/rlhf.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab rlhf
```

Expect: the same two closing lines. The saved total for the pattern is 117<!-- from: docs/runs/rlhf.json#pattern.value -->.

Add `--case 2` for the second patient list.

**Fix if stuck:** If the guard says no, the practice picks were too few or too mixed. The plain style is used.

### Step 3: Read the numbers

There are six patients and seven checks for each. Each patient runs three times. Code adds the
checks passed by the messages sent. The most possible is 126.

| Version | Reminder checks passed |
| --- | --- |
| Write once | 115<!-- from: docs/runs/rlhf.json#naive.value --> |
| Train, then write | 117<!-- from: docs/runs/rlhf.json#pattern.value --> |

The gap is small. It is two checks out of 126. Do not read much into it.

Expect: the two numbers in the table are the totals saved in `docs/runs/rlhf.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/rlhf.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `usable`. Make it always say yes. Then run the test:

```bash
uv run pytest tests/promises/test_rlhf.py
```

Expect: the test fails, because a reward model that picks wrong can now steer the writing.

**Fix if stuck:** If the test still passes, check that your edit is inside `usable` in `src/agentic_patterns/patterns/p44_rlhf.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p44_rlhf.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p44_rlhf.py`. The promise test is `tests/promises/test_rlhf.py`. The saved numbers are in `docs/runs/rlhf.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The patients here are checks written in code. So the reward model can only learn what the code
already knows. With real people, you would collect their picks.

Training happens on your machine in under a second. The cost is in the practice texts.

Real reward training changes the weights of a language model. This lab only changes which
instruction is sent.

**Next:** Go to [Know what you do not know](reflexive-metacognitive.md). It teaches an [agent](../glossary.md#c-agent) to say when it does not know.
