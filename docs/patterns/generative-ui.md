# Generate screens from typed blocks

## The problem

A campsite wants a booking screen that fits each request. Prices must be right. Taken pitches
must not be offered.

The first try asks the model to write the whole page as HTML. The model then writes every price
and button. One wrong tag reaches the customer as it is.

## How it works

<!-- canvas -->
![Generate screens from typed blocks.](../images/canvas/generative-ui.svg)
<!-- /canvas -->

This is a generated screen. The model picks the parts and code draws them.

1. The model returns structured output: a list of blocks.
2. A pitch block holds only the pitch id.
3. A guard drops any pitch that is unknown or taken.
4. Code looks up prices and writes every tag itself.

For example, a customer pastes a harmful tag. Code shows it as plain text.

### The flow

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

### Concepts

- A screen built this way is a [generated screen](../glossary.md#c-generative-ui).
- Each part of the screen is a [typed block](../glossary.md#c-typed-block).
- The list comes back as [structured output](../glossary.md#c-structured-output).
- The pitch check is a [guard](../glossary.md#c-guard).

## Run it

```bash
uv run lab generative-ui naive
uv run lab generative-ui
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are three requests, and each runs three times. Code reads each page for four things.

It must be safe. Its buttons must be real. Its prices must be right. It must offer the right pitches.
The most possible is 36.

| Version | Screen checks passed |
| --- | --- |
| Model writes the page | 34<!-- from: docs/runs/generative-ui.json#naive.value --> |
| Code draws the blocks | 35<!-- from: docs/runs/generative-ui.json#pattern.value --> |

The gap is one check, so do not read the score as proof. In our run one written page had a
button the app does not allow. One block screen left out a pitch that fit.

Now break it. Open the pattern file and find `free_pitch`. Make it return the first pitch when
it should return nothing. Then run the test:

```bash
uv run pytest tests/promises/test_generative_ui.py
```

The test fails, because a taken pitch can now reach the screen.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- An empty screen means every block was dropped. Print the blocks to see why.

## What to watch for

Code can stop bad tags, wrong prices and taken pitches. It cannot make the model pick every
pitch that fits. A note is still the model's own words.

The screen can only use the block kinds you wrote. A new kind needs new code.

## Where to go next

Go to [Split work between agents](multi-agent.md). It shares a job between roles.
