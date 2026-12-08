# Simulate before acting

## 1. Hook & Goal

**The problem:** A florist orders roses for a week. Too many roses die in the cooler. Too few means lost
sales.

The first try asks for an order and sends it. Nobody checks what the order would do.

**Your goal:** Run both ways on the same job. Compare this count: dollars lost to waste and missed sales. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Simulate each flower order before sending it.](../images/canvas/mental-loop.svg)

> **Shows:** how the pattern works in one picture: simulate each flower order before sending it.

<!-- /canvas -->

This is a simulation. Code runs the week in a pretend shop first.

1. The model suggests an order.
2. Code runs it against the forecast and counts the money lost.
3. The report goes back and the model does a retry with a better order.
4. After four tries, code sends the order that lost the least.

For example, a big order for one day fills the cooler. The report shows the binned stems.

```mermaid
sequenceDiagram
    participant Shop as Your code
    participant Model
    loop four tries
        Shop->>Model: suggest an order
        Model-->>Shop: order
        Shop->>Shop: run the pretend week
        alt this try lost the least
            Shop->>Shop: remember it
        end
    end
    Shop->>Shop: send the best order
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [simulation](../glossary.md#c-simulation) | A pretend run in code of what would happen. | A simulation is a copy of the real thing in code. |
| [retry](../glossary.md#c-retry) | Trying a failed step again. It only helps when the fault can pass. | Each retry uses the report from the last try. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab mental-loop naive
```

Expect: a Measure line that names dollars lost to waste and missed sales. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 364.4<!-- from: docs/runs/mental-loop.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab mental-loop
```

Expect: the same two closing lines. The saved total for the pattern is 322.4<!-- from: docs/runs/mental-loop.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** If the last pretend run lost more than an earlier one, that is fine. Code sends the best.

### Step 3: Read the numbers

There are three weeks. Code scores each final order against what people really bought.

| Version | Dollars lost |
| --- | --- |
| Send the first order | 364.4<!-- from: docs/runs/mental-loop.json#naive.value --> |
| Simulate first | 322.4<!-- from: docs/runs/mental-loop.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/mental-loop.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/mental-loop.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `best_order`. Make it return the last order it tried. Then
run the test:

```bash
uv run pytest tests/promises/test_mental_loop.py
```

Expect: the test fails, because a worse late try can now be sent.

**Fix if stuck:** If the test still passes, check that your edit is inside `best_order` in `src/agentic_patterns/patterns/p39_mental_loop.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p39_mental_loop.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p39_mental_loop.py`. The promise test is `tests/promises/test_mental_loop.py`. The saved numbers are in `docs/runs/mental-loop.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** Most of the gain in our run comes from one week. One week came out the same either way.

The pretend shop uses a forecast. If the forecast is poor, so is the choice.

**Next:** Go to [Vote across answers](ensemble.md). It asks several times and counts [votes](../glossary.md#c-vote).
