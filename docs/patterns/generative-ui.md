# Generate screens from typed blocks

## 1. Hook & Goal

**The problem:** A campsite wants a booking screen that fits each request. Prices must be right. Taken pitches
must not be offered.

The first try asks the model to write the whole page as HTML. The model then writes every price
and button. One wrong tag reaches the customer as it is.

**Your goal:** Run both ways on the same job. Compare this count: screen checks passed. Then break the guard and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Generate screens from typed blocks.](../images/canvas/generative-ui.svg)

> **Shows:** how the pattern works in one picture: generate screens from typed blocks.

<!-- /canvas -->

This is a generated screen. The model picks the parts and code draws them.

1. The model returns structured output: a list of blocks.
2. A pitch block holds only the pitch id.
3. A guard drops any pitch that is unknown or taken.
4. Code looks up prices and writes every tag itself.

For example, a customer pastes a harmful tag. Code shows it as plain text.

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    participant Person as Customer
    Person->>Code: a request
    Code->>Model: the request and the pitches
    Model-->>Code: a list of blocks
    alt the pitch is free
        Code->>Person: draw it with the stored price
    else unknown or taken
        Code->>Code: leave it out
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [generated screen](../glossary.md#c-generative-ui) | A screen whose parts the model chooses for each request. | A screen built this way is a generated screen. |
| [typed block](../glossary.md#c-typed-block) | A screen part of a known kind. Code knows how to draw it. | Each part of the screen is a typed block. |
| [structured output](../glossary.md#c-structured-output) | A reply in a fixed shape that your code can read. The model fills in the fields. | The list comes back as structured output. |
| [guard](../glossary.md#c-guard) | A check in code that stops a bad step. | The pitch check is a guard. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab generative-ui naive
```

Expect: a Measure line that names screen checks passed. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 34<!-- from: docs/runs/generative-ui.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab generative-ui
```

Expect: the same two closing lines. The saved total for the pattern is 35<!-- from: docs/runs/generative-ui.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** An empty screen means every block was dropped. Print the blocks to see why.

### Step 3: Read the numbers

There are three requests, and each runs three times. Code reads each page for four things.

It must be safe. Its buttons must be real. Its prices must be right. It must offer the right pitches.
The most possible is 36.

| Version | Screen checks passed |
| --- | --- |
| Model writes the page | 34<!-- from: docs/runs/generative-ui.json#naive.value --> |
| Code draws the blocks | 35<!-- from: docs/runs/generative-ui.json#pattern.value --> |

The gap is one check, so do not read the score as proof. In our run one written page had a
button the app does not allow. One block screen left out a pitch that fit.

Expect: the two numbers in the table are the totals saved in `docs/runs/generative-ui.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/generative-ui.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `free_pitch`. Make it return the first pitch when
it should return nothing. Then run the test:

```bash
uv run pytest tests/promises/test_generative_ui.py
```

Expect: the test fails, because a taken pitch can now reach the screen.

**Fix if stuck:** If the test still passes, check that your edit is inside `free_pitch` in `src/agentic_patterns/patterns/p64_generative_ui.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p64_generative_ui.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p64_generative_ui.py`. The promise test is `tests/promises/test_generative_ui.py`. The saved numbers are in `docs/runs/generative-ui.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** Code can stop bad tags, wrong prices and taken pitches. It cannot make the model pick every
pitch that fits. A note is still the model's own words.

The screen can only use the block kinds you wrote. A new kind needs new code.

**Next:** Go to [Split work between agents](multi-agent.md). It shares a job between roles.
