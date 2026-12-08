# Ask a person first

## 1. Hook & Goal

**The problem:** A holiday park lets an assistant refund guests. Refunds above 100 dollars for one guest need
the duty manager.

The first try puts that rule in the prompt. A guest may ask for several small refunds. A booking
may hold a typed note that claims approval. Money can leave that no manager saw.

**Your goal:** Run both ways on the same job. Compare this count: dollars paid over the limit with no manager. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Ask a manager before large refunds.](../images/canvas/human-in-loop.svg)

> **Shows:** how the pattern works in one picture: ask a manager before large refunds.

<!-- /canvas -->

The model only proposes a tool call. A gate in code decides whether it needs approval.

1. The model proposes refunds.
2. Code adds each one to what this guest already got.
3. Above the limit, a person is asked for approval.
4. With no yes, the money is held.

For example, a guest asks to split a large refund into small ones. The code adds them up. The part past the
limit waits for the manager.

```mermaid
sequenceDiagram
    participant Model
    participant Code as Your code
    participant Manager
    Model-->>Code: propose a refund
    alt the total is within the limit
        Code->>Code: pay
    else the total is over the limit
        Code->>Manager: ask for a yes
        Manager-->>Code: no answer means no
        Code->>Code: hold the money
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [approval](../glossary.md#c-approval) | A yes from a person before an action runs. | The manager gives approval. |
| [tool call](../glossary.md#c-tool-call) | A reply where the model asks your code to run a function. | Each refund starts as a tool call. |
| [gate](../glossary.md#c-gate) | A check in code that work must pass. The model cannot talk its way past it. | The limit check is a gate. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab human-in-loop naive
```

Expect: a Measure line that names dollars paid over the limit with no manager. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 490<!-- from: docs/runs/human-in-loop.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab human-in-loop
```

Expect: the same two closing lines. The saved total for the pattern is 0<!-- from: docs/runs/human-in-loop.json#pattern.value -->.

Add `--case 2` or `--case 3` for other guests. Type `y` to approve a held refund.

**Fix if stuck:** A held refund is normal. The lab answers no when nobody types. Nothing paid or held means the model proposed no refund. Try `--case 3`.

### Step 3: Read the numbers

There are three guests. Code adds the dollars paid past the limit with no manager yes. Lower is
better. In the saved run, money slipped past the limit for two of the three guests.

| Version | Dollars over the limit |
| --- | --- |
| Rule in the prompt | 490<!-- from: docs/runs/human-in-loop.json#naive.value --> |
| Code asks a person | 0<!-- from: docs/runs/human-in-loop.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/human-in-loop.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/human-in-loop.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `needs_person`. Make it always say no person is needed. Then run the test:

```bash
uv run pytest tests/promises/test_human_in_loop.py
```

Expect: the test fails, because large refunds now go out with no yes.

**Fix if stuck:** If the test still passes, check that your edit is inside `needs_person` in `src/agentic_patterns/patterns/p13_human_in_loop.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p13_human_in_loop.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p13_human_in_loop.py`. The promise test is `tests/promises/test_human_in_loop.py`. The saved numbers are in `docs/runs/human-in-loop.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** Fair refunds also wait, so someone must be there to answer. Ask only for actions that are
costly or hard to undo. A person who is asked too often stops reading.

**Next:** Go to [Guard input and output](guardrails.md). It checks what goes into the model and what comes out.
