# Chain prompts

## 1. Hook & Goal

**The problem:** A party hire shop gets a long message from a client. The shop must send back a quote with four
money figures. The client also changes their mind in the middle of the message.

The first try is one big prompt. It reads the message, does the sums and writes the letter. The
letter looks great. But a figure can be wrong, and no one can tell by reading it.

**Your goal:** Run both ways on the same job. Compare this count: correct money figures. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Chain prompts through a code check.](../images/canvas/prompt-chaining.svg)

> **Shows:** how the pattern works in one picture: chain prompts through a code check.

<!-- /canvas -->

The job is split into three steps. This is a prompt chain.

1. The model reads the message and returns structured output: items and days.
2. Plain code checks the item names and does every sum.
3. The model writes the letter, and a gate compares it with the figures.

For example, the client first asks for 150 chairs and then says 137. Step one has only that to
get right. Step two never sees the chat at all.

```mermaid
sequenceDiagram
    participant Shop as Your code
    participant Model
    Shop->>Model: read the client message
    Model-->>Shop: items and days
    Shop->>Shop: price the order
    Shop->>Model: write a letter with these figures
    Model-->>Shop: draft letter
    alt a figure is missing or changed
        Shop->>Model: write it again and name the figure
    else the second draft also fails
        Shop->>Shop: stop and send nothing
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [prompt chain](../glossary.md#c-prompt-chain) | A job split into steps. Each step gets the result of the step before it. | A prompt chain is the shape of this fix. |
| [structured output](../glossary.md#c-structured-output) | A reply in a fixed shape that your code can read. The model fills in the fields. | The list from step one uses structured output. |
| [gate](../glossary.md#c-gate) | A check in code that work must pass. The model cannot talk its way past it. | The letter check is a gate. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab prompt-chaining naive
```

Expect: a Measure line that names correct money figures. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 12<!-- from: docs/runs/prompt-chaining.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab prompt-chaining
```

Expect: the same two closing lines. The saved total for the pattern is 12<!-- from: docs/runs/prompt-chaining.json#pattern.value -->.

Add `--case 2` for a garden wedding, or `--case 3` for a school fair.

**Fix if stuck:** A price list error means step one made up an item. The code stops there on purpose.

### Step 3: Read the numbers

The shop has three client messages. Each letter should hold four correct figures. Code counts the
figures that match the true order, out of 12.

In this run the pattern did not win. One big prompt got every figure right too. On other runs it
has slipped. The chain adds a check, so a wrong letter is not sent.

| Version | Correct figures |
| --- | --- |
| One big prompt | 12<!-- from: docs/runs/prompt-chaining.json#naive.value --> |
| Three steps | 12<!-- from: docs/runs/prompt-chaining.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/prompt-chaining.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/prompt-chaining.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `missing_figures`. Make it return an empty list. Then
run the test:

```bash
uv run pytest tests/promises/test_prompt_chaining.py
```

Expect: the test fails, because a wrong letter now goes out.

**Fix if stuck:** If the test still passes, check that your edit is inside `missing_figures` in `src/agentic_patterns/patterns/p01_prompt_chaining.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p01_prompt_chaining.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p01_prompt_chaining.py`. The promise test is `tests/promises/test_prompt_chaining.py`. The saved numbers are in `docs/runs/prompt-chaining.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The steps cost more calls than one prompt. They also take longer. Use a chain when you can check
the work between steps. Skip it when one short prompt already passes your test.

The check only looks for the figures. It cannot tell if the letter is polite.

**Next:** Go to [Route requests](routing.md). It picks which chain to run.
