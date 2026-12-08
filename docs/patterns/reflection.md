# Review your own draft

## 1. Hook & Goal

**The problem:** A bakery writes a job ad. It must follow ten house rules, such as a word count and a
fixed last line.

The first try asks once, with all ten rules in the prompt. The ad reads well. It still breaks some
rules.

**Your goal:** Run both ways on the same job. Compare this count: house rules followed. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Review each draft against the house rules.](../images/canvas/reflection.svg)

> **Shows:** how the pattern works in one picture: review each draft against the house rules.

<!-- /canvas -->

This is reflection. The model checks its own draft, then writes it again.

1. The model writes a first draft.
2. A second request only judges. It quotes the words, then says pass or fail for each rule.
3. Code lists every rule that failed or was skipped. This list is the gate.
4. The model rewrites the draft. This can happen two times.
5. Every rewrite is judged, the last one too. The draft with the fewest failed rules wins.

For example, a review may find an exclamation mark. The rewrite takes it out.

```mermaid
sequenceDiagram
    participant Shop as Your code
    participant Model
    Shop->>Model: write the ad
    Model-->>Shop: draft
    Shop->>Model: check each rule
    Model-->>Shop: pass or fail
    alt a rule failed or was skipped
        Shop->>Model: rewrite and fix it
        Model-->>Shop: new draft
    else all rules passed
        Shop->>Shop: keep the draft
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [Reflection](../glossary.md#c-reflection) | The model checks its own draft and then writes it again. | Reflection is the loop of draft, review and rewrite. |
| [gate](../glossary.md#c-gate) | A check in code that work must pass. The model cannot talk its way past it. | The list of failed rules works as a gate. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab reflection naive
```

Expect: a Measure line that names house rules followed. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 23<!-- from: docs/runs/reflection.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab reflection
```

Expect: the same two closing lines. The saved total for the pattern is 29<!-- from: docs/runs/reflection.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** If a rule still fails at the end, the two rounds ran out. The last review shows which one.

### Step 3: Read the numbers

There are three jobs with ten rules each. Code checks the final ad, out of 30.

| Version | Rules followed |
| --- | --- |
| Ask once | 23<!-- from: docs/runs/reflection.json#naive.value --> |
| Draft and review | 29<!-- from: docs/runs/reflection.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/reflection.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/reflection.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `to_fix`. Make it return an empty list. Then
run the test:

```bash
uv run pytest tests/promises/test_reflection.py
```

Expect: the test fails, because a draft with broken rules is now kept.

**Fix if stuck:** If the test still passes, check that your edit is inside `to_fix` in `src/agentic_patterns/patterns/p04_reflection.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p04_reflection.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p04_reflection.py`. The promise test is `tests/promises/test_reflection.py`. The saved numbers are in `docs/runs/reflection.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The review is the model judging itself. It can miss things or complain about good text.
When code can check a rule, let code check it.

It costs more calls than asking once.

**Next:** Go to [Call tools](tool-calling.md). It lets the model look things up.
