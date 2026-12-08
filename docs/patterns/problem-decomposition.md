# Break down a problem

## 1. Hook & Goal

**The problem:** A caterer costs a wedding weekend. There are three meals and eight cost lines for each,
from food to the bar.

The first try asks one big question for the whole weekend. You might expect it to slip on some
lines. In our run it did very well.

**Your goal:** Run both ways on the same job. Compare this count: cost lines that are right. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Split a catering quote into small questions.](../images/canvas/problem-decomposition.svg)

> **Shows:** how the pattern works in one picture: split a catering quote into small questions.

<!-- /canvas -->

This is decomposition. Each cost line gets its own question.

1. Code picks one cost line of one meal.
2. The model reads the order and only the rule for that line.
3. Code reads the answer. A missing answer is asked again, never counted as zero.
4. Code can then add the parts.

For example, the cake question carries the cake rule and nothing about the bar.

```mermaid
sequenceDiagram
    participant Chef as Your code
    participant Model
    loop each cost line
        Chef->>Model: cost this one line
        Model-->>Chef: sums and an answer
        alt no answer line
            Chef->>Model: ask again
        end
    end
    Chef->>Chef: add the parts
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [Decomposition](../glossary.md#c-decomposition) | Splitting a big job into small parts. | Decomposition means splitting a job into small parts. |
| [token](../glossary.md#c-token) | A small piece of text that the model reads or writes. | Every question costs more than one token. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab problem-decomposition naive
```

Expect: a Measure line that names cost lines that are right. A line with the calls, tokens and cost follows. The saved total for this version is 39<!-- from: docs/runs/problem-decomposition.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab problem-decomposition
```

Expect: the same two closing lines. The saved total for the pattern is 41<!-- from: docs/runs/problem-decomposition.json#pattern.value -->.

Add `--case 2` for the other weekend.

**Fix if stuck:** If you see "so no quote is sent", one part never gave an answer line. This is on purpose.

### Step 3: Read the numbers

There are two weekends with 24 lines each. Code works out every line from the same rules.

The pattern did not win in a way you can trust. The gap is small, and in an earlier run it went
the other way.

| Version | Correct cost lines |
| --- | --- |
| One big question | 39<!-- from: docs/runs/problem-decomposition.json#naive.value --> |
| Many small questions | 41<!-- from: docs/runs/problem-decomposition.json#pattern.value --> |

The first try made 2<!-- from: docs/runs/problem-decomposition.json#naive.calls --> model calls. The pattern made 48<!-- from: docs/runs/problem-decomposition.json#pattern.calls -->.

Expect: the two numbers in the table are the totals saved in `docs/runs/problem-decomposition.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/problem-decomposition.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `read_answer`. Make it return `0.0`. Then
run the test:

```bash
uv run pytest tests/promises/test_problem_decomposition.py
```

Expect: the test fails, because a part with no answer is now counted as zero.

**Fix if stuck:** If the test still passes, check that your edit is inside `read_answer` in `src/agentic_patterns/patterns/p17c_problem_decomposition.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p17c_problem_decomposition.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p17c_problem_decomposition.py`. The promise test is `tests/promises/test_problem_decomposition.py`. The saved numbers are in `docs/runs/problem-decomposition.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The small questions used far more calls and tokens. They gave no clear gain here. Try one
question first and measure it.

Splitting still helps when one question is too big for the model. It also shows which part is wrong.
This job did not need it.

**Next:** Go to [Explore before you answer](exploration-discovery.md). It looks before it answers.
