# Cut model cost

## 1. Hook & Goal

**The problem:** An insurance broker gets letters all day. Each one needs a desk and a level of urgency. The
rules are in a long handbook.

The first try is the safe choice. The strong model reads the whole handbook for each letter. It
works, and it costs a lot. Most letters are easy, and the handbook never changes.

**Your goal:** Run both ways on the same job. Compare this count: cost of each right letter in millionths of a dollar, added over trays. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Cut model cost by routing letters.](../images/canvas/resource-optimization.svg)

> **Shows:** how the pattern works in one picture: cut model cost by routing letters.

<!-- /canvas -->

Two ideas cut the bill: model routing and prompt caching.

1. The handbook is marked for caching, so it is cheap to read again.
2. The small model gives structured output: desk, urgency, and if it is hard.
3. Code sends only the hard ones to the strong model.

For example, a letter about a double payment is easy. A letter with a broken door and a double
charge is hard. Only the second one is passed up.

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Small as Small model
    participant Strong as Strong model
    Code->>Small: handbook and letter
    Small-->>Code: desk, urgency, hard or not
    alt the letter is hard
        Code->>Strong: handbook and letter
        Strong-->>Code: desk and urgency
    else the letter is easy
        Code->>Code: file it now
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [model routing](../glossary.md#c-model-routing) | Picking which model gets a job. Easy jobs go to a small, cheap one. | Picking a model for each letter is model routing. |
| [prompt caching](../glossary.md#c-prompt-caching) | The provider keeps a long, unchanging part of your request. Reading it again costs less. | Keeping the handbook ready is prompt caching. |
| [structured output](../glossary.md#c-structured-output) | A reply in a fixed shape that your code can read. The model fills in the fields. | The reply with desk and urgency is structured output. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab resource-optimization naive
```

Expect: a Measure line. It names cost of each right letter in millionths of a dollar, added over trays. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 24695<!-- from: docs/runs/resource-optimization.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab resource-optimization
```

Expect: the same two closing lines. The saved total for the pattern is 4244<!-- from: docs/runs/resource-optimization.json#pattern.value -->.

The run shows who filed each letter and how many tokens came from the cache. Try `--case 2`
and `--case 3`.

**Fix if stuck:** A short block is not cached. If the cache count stays at zero, the block may be too small. The cache fades after a quiet spell. The first call after that pays full price.

### Step 3: Read the numbers

There are three trays of five letters. For each tray, code divides the cost by the letters
filed right. It adds the three results. A cheap wrong answer makes the number worse.

The unit is a millionth of a dollar. The cost is an estimate from token counts, not a bill.

| Version | Cost for each right letter |
| --- | --- |
| Strong model every time | 24695<!-- from: docs/runs/resource-optimization.json#naive.value --> |
| Routing and caching | 4244<!-- from: docs/runs/resource-optimization.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/resource-optimization.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/resource-optimization.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `needs_strong`. Make it always return False. Then run the test:

```bash
uv run pytest tests/promises/test_resource_optimization.py
```

Expect: the test fails, because a hard letter now stays with the small model.

**Fix if stuck:** If the test still passes, check that your edit is inside `needs_strong` in `src/agentic_patterns/patterns/p16_resource_optimization.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p16_resource_optimization.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p16_resource_optimization.py`. The promise test is `tests/promises/test_resource_optimization.py`. The saved numbers are in `docs/runs/resource-optimization.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The small model judges how hard a letter is. It can be sure and wrong. Check a sample of easy
letters by hand.

The numbers move from run to run, since they depend on how many letters are passed up. The
estimate also leaves out the small extra fee for writing to the cache.

**Next:** Go to [Trace every call](monitoring.md). It shows what each call really did.
