# Pass typed messages

## The problem

A flower shop takes orders by phone. The desk tells the florist, and the news moves on to
the driver.

The first try has each agent write a short note for the next one. Each note sounds fine. A detail
such as a door code or an allergy can drop out on the way.

## How it works

<!-- canvas -->
![Pass a flower order as a typed message.](../images/canvas/inter-agent-communication.svg)

Step through [Pass a flower order as a typed message](https://canvas.learnwithparam.com/case.html#patterns-agents/2) one part at a time.
<!-- /canvas -->

The desk agent fills one typed message as structured output. Later steps read its fields.

1. The desk agent records the order in named fields.
2. Code refuses the message while any field is empty.
3. The florist reads only what the bouquet needs.
4. Code copies the driver fields straight into the ticket.

For example, the caller gives a door code. It goes into its own field. No later agent has to retell it,
so no later agent can drop it.

### The flow

```mermaid
sequenceDiagram
    participant Desk as Desk agent
    participant Code as Your code
    participant Florist
    Desk-->>Code: order fields
    alt a field is empty
        Code->>Desk: fill the empty field
    else it is still empty
        Code->>Code: stop and hand nothing over
    end
    Code->>Florist: bouquet and allergy
    Code->>Code: copy fields to the driver ticket
```

### Concepts

- The order is a [typed message](../glossary.md#c-typed-message).
- The desk and the florist are each an [agent](../glossary.md#c-agent).
- The desk reply is [structured output](../glossary.md#c-structured-output).

## Run it

```bash
uv run lab inter-agent-communication naive
uv run lab inter-agent-communication
```

Add `--case 2` or `--case 3` for other phone calls.

## Prove it

There are three phone calls. Code checks six ticket fields against what each caller said. Each
call runs three times. The most possible is 54.

| Version | Correct ticket fields |
| --- | --- |
| Notes passed along | 51<!-- from: docs/runs/inter-agent-communication.json#naive.value --> |
| One typed message | 52<!-- from: docs/runs/inter-agent-communication.json#pattern.value --> |

Now break it. Open the pattern file and find `missing_fields`. Make it return an empty list. Then run the test:

```bash
uv run pytest tests/promises/test_inter_agent_communication.py
```

The test fails, because an order with an empty field is now passed on.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- An error about an incomplete order means a field stayed empty. The code stops there on purpose.

## What to watch for

The gain in the saved run is small, only one field. Plain notes got most fields right
too. A typed message cannot fix a field the desk heard wrong.

## Where to go next

Go to [Nest one workflow inside another](subgraphs.md). It puts a whole workflow inside one step.
