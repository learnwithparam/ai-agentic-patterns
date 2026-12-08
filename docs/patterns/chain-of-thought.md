# Reason step by step

## 1. Hook & Goal

**The problem:** A theme park prices a group visit. There are ticket types, a group discount, a weekend
fee, parking and free lunches.

The first try gives the same rules and asks for the total. It says nothing about steps. We
wanted to see if asking for steps helps.

**Your goal:** Run both ways on the same job. Compare this count: group prices that are right. Then break the guard and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Show each step before the final price.](../images/canvas/chain-of-thought.svg)

> **Shows:** how the pattern works in one picture: show each step before the final price.

<!-- /canvas -->

This is chain of thought. The model writes its steps before the final figure.

1. The model counts who pays and applies each rule in order.
2. It ends with one line that starts with TOTAL.
3. A guard in code reads only that line. With no such line, it asks again, then stops.

For example, the model first counts the children. Only then does it find the discount.

```mermaid
sequenceDiagram
    participant Park as Your code
    participant Model
    Park->>Model: work step by step
    Model-->>Park: steps and a total line
    alt the total line is there
        Park->>Park: read the price
    else no total line
        Park->>Model: ask again
        Park->>Park: if still none, quote nothing
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [Chain of thought](../glossary.md#c-chain-of-thought) | The model writes its steps before it gives the answer. | Chain of thought means writing the steps first. |
| [guard](../glossary.md#c-guard) | A check in code that stops a bad step. | Code that checks the last line is a guard. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab chain-of-thought naive
```

Expect: a Measure line that names group prices that are right. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 6<!-- from: docs/runs/chain-of-thought.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab chain-of-thought
```

Expect: the same two closing lines. The saved total for the pattern is 6<!-- from: docs/runs/chain-of-thought.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** If you see "no total line", the reply did not end the right way. Run it again.

### Step 3: Read the numbers

There are six groups. A price counts only when it is right to the cent.

| Version | Correct prices | Tokens used |
| --- | --- | --- |
| Ask for the total | 6<!-- from: docs/runs/chain-of-thought.json#naive.value --> | 6486<!-- from: docs/runs/chain-of-thought.json#naive.tokens --> |
| Step by step | 6<!-- from: docs/runs/chain-of-thought.json#pattern.value --> | 7138<!-- from: docs/runs/chain-of-thought.json#pattern.tokens --> |

The pattern did not win. Both versions priced every group right. The token counts are close.
That suggests the model wrote out its working even when nobody asked.

Expect: the two numbers in the table are the totals saved in `docs/runs/chain-of-thought.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/chain-of-thought.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `read_total`. Make it return `0.0`. Then
run the test:

```bash
uv run pytest tests/promises/test_chain_of_thought.py
```

Expect: the test fails, because a reply with no total line now gives a price.

**Fix if stuck:** If the test still passes, check that your edit is inside `read_total` in `src/agentic_patterns/patterns/p17a_chain_of_thought.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p17a_chain_of_thought.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p17a_chain_of_thought.py`. The promise test is `tests/promises/test_chain_of_thought.py`. The saved numbers are in `docs/runs/chain-of-thought.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** Try the plain request first. Add the steps only when you can measure a gain. A reply that is
forced into one number field gives the model no room to work.

The steps are not proof. Check the final figure when it matters.

**Next:** Go to [Correct mistakes from errors](self-correction.md). It checks rows and sends back the bad ones.
