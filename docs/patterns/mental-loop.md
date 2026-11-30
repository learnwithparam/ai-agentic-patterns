# Simulate before acting

## The problem

A florist orders roses for a week. Too many roses die in the cooler. Too few means lost
sales.

The first try asks for an order and sends it. Nobody checks what the order would do.

## How it works

<!-- canvas -->
![Simulate each flower order before sending it.](../images/canvas/mental-loop.svg)

Step through [Simulate each flower order before sending it](https://canvas.learnwithparam.com/case.html#patterns-reasoning/11) one part at a time.
<!-- /canvas -->

This is a simulation. Code runs the week in a pretend shop first.

1. The model suggests an order.
2. Code runs it against the forecast and counts the money lost.
3. The report goes back and the model does a retry with a better order.
4. After four tries, code sends the order that lost the least.

For example, a big order for one day fills the cooler. The report shows the binned stems.

### The flow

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

### Concepts

- A [simulation](../glossary.md#c-simulation) is a copy of the real thing in code.
- Each [retry](../glossary.md#c-retry) uses the report from the last try.

## Run it

```bash
uv run lab mental-loop naive
uv run lab mental-loop
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are three weeks. Code scores each final order against what people really bought.

| Version | Dollars lost |
| --- | --- |
| Send the first order | 364.4<!-- from: docs/runs/mental-loop.json#naive.value --> |
| Simulate first | 322.4<!-- from: docs/runs/mental-loop.json#pattern.value --> |

Now break it. Open the pattern file and find `best_order`. Make it return the last order it tried. Then
run the test:

```bash
uv run pytest tests/promises/test_mental_loop.py
```

The test fails, because a worse late try can now be sent.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- If the last pretend run lost more than an earlier one, that is fine. Code sends the best.

## What to watch for

Most of the gain in our run comes from one week. One week came out the same either way.

The pretend shop uses a forecast. If the forecast is poor, so is the choice.

## Where to go next

Go to [Vote across answers](ensemble.md). It asks several times and counts votes.
