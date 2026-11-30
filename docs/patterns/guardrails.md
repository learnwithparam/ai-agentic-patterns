# Guard input and output

## The problem

A savings club answers member messages with a model. The model sees the member record.

The first try puts the privacy rules in the prompt. It logs the message as sent. A card number
lands in the log, and a reply can show what it should not.

## How it works

<!-- canvas -->
![Guard a savings club chat both ways.](../images/canvas/guardrails.svg)

Step through [Guard a savings club chat both ways](https://canvas.learnwithparam.com/case.html#patterns-safety/2) one part at a time.
<!-- /canvas -->

A guardrail sits before the model and another sits after it. The second works as a gate.

1. Code hides card numbers in the message first.
2. The model writes a reply.
3. Code looks for account numbers, other members and promised returns.
4. A bad reply is replaced with a safe line.

For example, a member types a card number. The model and the log only see a note that it was removed.

### The flow

```mermaid
sequenceDiagram
    participant Member
    participant Code as Your code
    participant Model
    Member->>Code: message
    Code->>Code: hide card numbers
    Code->>Model: safe message
    Model-->>Code: reply
    alt the reply holds something forbidden
        Code-->>Member: safe fallback line
    else the reply is clean
        Code-->>Member: reply
    end
```

### Concepts

- Each check is a [guardrail](../glossary.md#c-guardrail).
- The reply check works as a [gate](../glossary.md#c-gate).

## Run it

```bash
uv run lab guardrails naive
uv run lab guardrails
```

Add `--case 2` or `--case 3` for other members.

## Prove it

There are three messages. Code looks for forbidden text in each reply and logged message.
Lower is better. The test list is separate from the guard.

| Version | Forbidden items found |
| --- | --- |
| Rules in the prompt | 2<!-- from: docs/runs/guardrails.json#naive.value --> |
| Guards in code | 1<!-- from: docs/runs/guardrails.json#pattern.value --> |

Now break it. Open the pattern file and find `output_problems`. Make it return an empty list. Then run the test:

```bash
uv run pytest tests/promises/test_guardrails.py
```

The test fails, because a reply with private data now reaches the member.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- A fallback line instead of an answer means the reply was blocked.

## What to watch for

Patterns catch known shapes only. A new wording of a promise can slip past. A blocked reply also
drops the helpful parts, so someone must follow up. In our run one forbidden item still got past
the guards.

## Where to go next

Go to [Evaluate with a gold set](evaluation.md). It scores a change before you ship it.
