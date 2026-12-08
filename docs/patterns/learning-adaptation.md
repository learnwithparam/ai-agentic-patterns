# Learn from corrections

## 1. Hook & Goal

**The problem:** A design studio files its costs under a few headings. The studio has its own habits. For
example, coffee goes under client care, since clients drink it.

The first try files each cost on its own. A person fixes the wrong ones by hand. The model
never hears about the fix, so it makes the same mistake again.

**Your goal:** Run both ways on the same job. Compare this count: expenses filed the house way. Then break the guard and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Reuse past fixes when filing costs.](../images/canvas/learning-adaptation.svg)

> **Shows:** how the pattern works in one picture: reuse past fixes when filing costs.

<!-- /canvas -->

Each correction is saved. The next request shows the saved ones to the model.

1. The model files one cost.
2. If the person files it another way, that is a correction.
3. A guard checks the heading exists, then saves it as memory.

For example, one coffee cost is fixed. The next coffee cost is then shown that fix.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [correction](../glossary.md#c-correction) | The right answer that a person gives after a wrong one. | The fix from the person is a correction. |
| [memory](../glossary.md#c-memory) | Notes your code keeps and sends again later. | The saved fixes are the memory. |
| [guard](../glossary.md#c-guard) | A check in code that stops a bad step. | The check on the heading is a guard. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab learning-adaptation naive
```

Expect: a Measure line that names expenses filed the house way. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 2<!-- from: docs/runs/learning-adaptation.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab learning-adaptation
```

Expect: the same two closing lines. The saved total for the pattern is 7<!-- from: docs/runs/learning-adaptation.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** The first cost of a new kind can still be wrong. There is no fix for it yet. A fix helps only when the model sees that two costs are alike.

### Step 3: Read the numbers

There are two months of costs. Code compares each heading with the studio's own choice. It
counts the matches, out of 20. More is better. In the lab, the saved choice plays the person.

| Version | Filed the studio's way |
| --- | --- |
| No memory | 2<!-- from: docs/runs/learning-adaptation.json#naive.value --> |
| Saved fixes | 7<!-- from: docs/runs/learning-adaptation.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/learning-adaptation.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/learning-adaptation.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `remember`. Make it save any heading, even a typo. Then run the test:

```bash
uv run pytest tests/promises/test_learning_adaptation.py
```

Expect: the test fails, because the typo is now shown to the model as a rule.

**Fix if stuck:** If the test still passes, check that your edit is inside `remember` in `src/agentic_patterns/patterns/p09_learning_adaptation.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p09_learning_adaptation.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p09_learning_adaptation.py`. The promise test is `tests/promises/test_learning_adaptation.py`. The saved numbers are in `docs/runs/learning-adaptation.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The list of fixes grows with each month. Remove old ones when a habit changes. A wrong fix will
also be copied, so let people delete one.

**Next:** Go to [Answer from documents](knowledge-retrieval.md). It finds the text to answer from.
