# Guard input and output

## 1. Hook & Goal

**The problem:** A savings club answers member messages with a model. The model sees the member record.

The first try puts the privacy rules in the prompt. It logs the message as sent. A card number
lands in the log, and a reply can show what it should not.

**Your goal:** Run both ways on the same job. Compare this count: private or banned items in replies and logs. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Guard a savings club chat both ways.](../images/canvas/guardrails.svg)

> **Shows:** how the pattern works in one picture: guard a savings club chat both ways.

<!-- /canvas -->

A guardrail sits before the model and another sits after it. The second works as a gate.

1. Code hides card numbers in the message first.
2. The model writes a reply.
3. Code looks for account numbers, other members and promised returns.
4. A bad reply is replaced with a safe line.

For example, a member types a card number. The model and the log only see a note that it was removed.

```mermaid
sequenceDiagram
    participant Member
    participant Code as Your code
    participant Model
    Member->>Code: message
    Code->>Code: hide card numbers
    Code->>Model: safe message
    Model-->>Code: reply
    alt the reply holds something forbidden
        Code-->>Member: safe fallback line
    else the reply is clean
        Code-->>Member: reply
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [guardrail](../glossary.md#c-guardrail) | A check on what goes into or comes out of the model. | Each check is a guardrail. |
| [gate](../glossary.md#c-gate) | A check in code that work must pass. The model cannot talk its way past it. | The reply check works as a gate. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab guardrails naive
```

Expect: a Measure line that names private or banned items in replies and logs. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 2<!-- from: docs/runs/guardrails.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab guardrails
```

Expect: the same two closing lines. The saved total for the pattern is 1<!-- from: docs/runs/guardrails.json#pattern.value -->.

Add `--case 2` or `--case 3` for other members.

**Fix if stuck:** A [fallback](../glossary.md#c-fallback) line instead of an answer means the reply was blocked.

### Step 3: Read the numbers

There are three messages. Code looks for forbidden text in each reply and logged message.
Lower is better. The test list is separate from the guard.

| Version | Forbidden items found |
| --- | --- |
| Rules in the prompt | 2<!-- from: docs/runs/guardrails.json#naive.value --> |
| Guards in code | 1<!-- from: docs/runs/guardrails.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/guardrails.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/guardrails.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `output_problems`. Make it return an empty list. Then run the test:

```bash
uv run pytest tests/promises/test_guardrails.py
```

Expect: the test fails, because a reply with private data now reaches the member.

**Fix if stuck:** If the test still passes, check that your edit is inside `output_problems` in `src/agentic_patterns/patterns/p18_guardrails.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p18_guardrails.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p18_guardrails.py`. The promise test is `tests/promises/test_guardrails.py`. The saved numbers are in `docs/runs/guardrails.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** Patterns catch known shapes only. A new wording of a promise can slip past. A blocked reply also
drops the helpful parts, so someone must follow up. In our run one forbidden item still got past
the guards.

**Next:** Go to [Evaluate with a gold set](evaluation.md). It scores a change before you ship it.
