# Evaluate with a gold set

## 1. Hook & Goal

**The problem:** A laundrette tags its reviews with a model. Someone sees one wrong tag and edits the prompt.

The first try checks that one review again. It now looks right, so the edit ships. Nobody checks
what else changed.

**Your goal:** Run both ways on the same job. Compare this count: reviews tagged right after the change. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Score a prompt change on a gold set.](../images/canvas/evaluation.svg)

> **Shows:** how the pattern works in one picture: score a prompt change on a gold set.

<!-- /canvas -->

Every prompt change is scored on a gold set before it ships. The score is the gate.

1. A person labels a set of reviews once.
2. The old prompt and the new prompt both tag that set.
3. Code counts the matches for each.
4. The new prompt ships only if its score is not lower.

For example, a new line says any mention of money counts as price. A drink price review then looks right.
Reviews about the card reader can now get the wrong tag. The gold set shows it.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [gold set](../glossary.md#c-gold-set) | Examples that a person has marked with the right answers. | The labelled reviews are the gold set. |
| [gate](../glossary.md#c-gate) | A check in code that work must pass. The model cannot talk its way past it. | The score rule is a gate. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab evaluation naive
```

Expect: a Measure line that names reviews tagged right after the change. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 14<!-- from: docs/runs/evaluation.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab evaluation
```

Expect: the same two closing lines. The saved total for the pattern is 21<!-- from: docs/runs/evaluation.json#pattern.value -->.

Add `--case 2` or `--case 3` for other prompt changes.

**Fix if stuck:** A score can move between runs. The model does not answer the same way each time.

### Step 3: Read the numbers

There are three proposed changes. After each choice, the shipped prompt tags fresh reviews.
Code counts the right tags across all three. The most possible is 24.

| Version | Reviews tagged right |
| --- | --- |
| Try one example | 14<!-- from: docs/runs/evaluation.json#naive.value --> |
| Score on a gold set | 21<!-- from: docs/runs/evaluation.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/evaluation.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/evaluation.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `ship_decision`. Make it always say yes. Then run the test:

```bash
uv run pytest tests/promises/test_evaluation.py
```

Expect: the test fails, because a worse prompt now ships.

**Fix if stuck:** If the test still passes, check that your edit is inside `ship_decision` in `src/agentic_patterns/patterns/p19a_evaluation.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p19a_evaluation.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p19a_evaluation.py`. The promise test is `tests/promises/test_evaluation.py`. The saved numbers are in `docs/runs/evaluation.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** A small gold set can miss things. Add each new failure to it. Equal scores let a change ship,
so raise that bar if changes are risky.

**Next:** Go to [Hide personal data](anonymization.md). It hides personal data before it leaves your machine.
