# Chain prompts

## The problem

A party hire shop gets a long message from a client. The shop must send back a quote with four
money figures. The client also changes their mind in the middle of the message.

The first try is one big prompt. It reads the message, does the sums and writes the letter. The
letter looks great. But a figure can be wrong, and no one can tell by reading it.

## How it works

<!-- canvas -->
![Chain prompts through a code check.](../images/canvas/prompt-chaining.svg)

Step through [Chain prompts through a code check](https://canvas.learnwithparam.com/case.html#patterns-foundations/1) one part at a time.
<!-- /canvas -->

The job is split into three steps. This is a prompt chain.

1. The model reads the message and returns structured output: items and days.
2. Plain code checks the item names and does every sum.
3. The model writes the letter, and a gate compares it with the figures.

For example, the client first asks for 150 chairs and then says 137. Step one has only that to
get right. Step two never sees the chat at all.

### The flow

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

### Concepts

- A [prompt chain](../glossary.md#c-prompt-chain) is the shape of this fix.
- The list from step one uses [structured output](../glossary.md#c-structured-output).
- The letter check is a [gate](../glossary.md#c-gate).

## Run it

```bash
uv run lab prompt-chaining naive
uv run lab prompt-chaining
```

Add `--case 2` for a garden wedding, or `--case 3` for a school fair.

## Prove it

The shop has three client messages. Each letter should hold four correct figures. Code counts the
figures that match the true order, out of 12.

In this run the pattern did not win. One big prompt got every figure right too. On other runs it
has slipped. The chain adds a check, so a wrong letter is not sent.

| Version | Correct figures |
| --- | --- |
| One big prompt | 12<!-- from: docs/runs/prompt-chaining.json#naive.value --> |
| Three steps | 12<!-- from: docs/runs/prompt-chaining.json#pattern.value --> |

Now break it. Open the pattern file and find `missing_figures`. Make it return an empty list. Then
run the test:

```bash
uv run pytest tests/promises/test_prompt_chaining.py
```

The test fails, because a wrong letter now goes out.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- A price list error means step one made up an item. The code stops there on purpose.

## What to watch for

The steps cost more calls than one prompt. They also take longer. Use a chain when you can check
the work between steps. Skip it when one short prompt already passes your test.

The check only looks for the figures. It cannot tell if the letter is polite.

## Where to go next

Go to [Route requests](routing.md). It picks which chain to run.
