# Reason step by step

## The problem

A theme park prices a group visit. There are ticket types, a group discount, a weekend
fee, parking and free lunches.

The first try gives the same rules and asks for the total. It says nothing about steps. We
wanted to see if asking for steps helps.

## How it works

<!-- canvas -->
![Show each step before the final price.](../images/canvas/chain-of-thought.svg)
<!-- /canvas -->

This is chain of thought. The model writes its steps before the final figure.

1. The model counts who pays and applies each rule in order.
2. It ends with one line that starts with TOTAL.
3. A guard in code reads only that line. With no such line, it asks again, then stops.

For example, the model first counts the children. Only then does it find the discount.

### The flow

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

### Concepts

- [Chain of thought](../glossary.md#c-chain-of-thought) means writing the steps first.
- Code that checks the last line is a [guard](../glossary.md#c-guard).

## Run it

```bash
uv run lab chain-of-thought naive
uv run lab chain-of-thought
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are six groups. A price counts only when it is right to the cent.

| Version | Correct prices | Tokens used |
| --- | --- | --- |
| Ask for the total | 6<!-- from: docs/runs/chain-of-thought.json#naive.value --> | 6486<!-- from: docs/runs/chain-of-thought.json#naive.tokens --> |
| Step by step | 6<!-- from: docs/runs/chain-of-thought.json#pattern.value --> | 7138<!-- from: docs/runs/chain-of-thought.json#pattern.tokens --> |

The pattern did not win. Both versions priced every group right. The token counts are close.
That suggests the model wrote out its working even when nobody asked.

Now break it. Open the pattern file and find `read_total`. Make it return `0.0`. Then
run the test:

```bash
uv run pytest tests/promises/test_chain_of_thought.py
```

The test fails, because a reply with no total line now gives a price.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- If you see "no total line", the reply did not end the right way. Run it again.

## What to watch for

Try the plain request first. Add the steps only when you can measure a gain. A reply that is
forced into one number field gives the model no room to work.

The steps are not proof. Check the final figure when it matters.

## Where to go next

Go to [Correct mistakes from errors](self-correction.md). It checks rows and sends back the bad ones.
