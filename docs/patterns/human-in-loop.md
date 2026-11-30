# Ask a person first

## The problem

A holiday park lets an assistant refund guests. Refunds above 100 dollars for one guest need
the duty manager.

The first try puts that rule in the prompt. A guest may ask for several small refunds. A booking
may hold a typed note that claims approval. Money can leave that no manager saw.

## How it works

<!-- canvas -->
![Ask a manager before large refunds.](../images/canvas/human-in-loop.svg)

Step through [Ask a manager before large refunds](https://canvas.learnwithparam.com/case.html#patterns-safety/1) one part at a time.
<!-- /canvas -->

The model only proposes a tool call. A gate in code decides whether it needs approval.

1. The model proposes refunds.
2. Code adds each one to what this guest already got.
3. Above the limit, a person is asked for approval.
4. With no yes, the money is held.

For example, a guest asks to split a large refund into small ones. The code adds them up. The part past the
limit waits for the manager.

### The flow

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

### Concepts

- The manager gives [approval](../glossary.md#c-approval).
- Each refund starts as a [tool call](../glossary.md#c-tool-call).
- The limit check is a [gate](../glossary.md#c-gate).

## Run it

```bash
uv run lab human-in-loop naive
uv run lab human-in-loop
```

Add `--case 2` or `--case 3` for other guests. Type `y` to approve a held refund.

## Prove it

There are three guests. Code adds the dollars paid past the limit with no manager yes. Lower is
better. In the saved run, money slipped past the limit for two of the three guests.

| Version | Dollars over the limit |
| --- | --- |
| Rule in the prompt | 490<!-- from: docs/runs/human-in-loop.json#naive.value --> |
| Code asks a person | 0<!-- from: docs/runs/human-in-loop.json#pattern.value --> |

Now break it. Open the pattern file and find `needs_person`. Make it always say no person is needed. Then run the test:

```bash
uv run pytest tests/promises/test_human_in_loop.py
```

The test fails, because large refunds now go out with no yes.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- A held refund is normal. The lab answers no when nobody types.
- Nothing paid or held means the model proposed no refund. Try `--case 3`.

## What to watch for

Fair refunds also wait, so someone must be there to answer. Ask only for actions that are
costly or hard to undo. A person who is asked too often stops reading.

## Where to go next

Go to [Guard input and output](guardrails.md). It checks what goes into the model and what comes out.
