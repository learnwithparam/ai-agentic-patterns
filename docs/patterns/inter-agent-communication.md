# Pass typed messages

## 1. Hook & Goal

**The problem:** A flower shop takes orders by phone. The desk tells the florist, and the news moves on to
the driver.

The first try has each agent write a short note for the next one. Each note sounds fine. A detail
such as a door code or an allergy can drop out on the way.

**Your goal:** Run both ways on the same job. Compare this count: correct fields on the driver's ticket. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Pass a flower order as a typed message.](../images/canvas/inter-agent-communication.svg)

> **Shows:** how the pattern works in one picture: pass a flower order as a typed message.

<!-- /canvas -->

The desk agent fills one typed message as structured output. Later steps read its fields.

1. The desk agent records the order in named fields.
2. Code refuses the message while any field is empty.
3. The florist reads only what the bouquet needs.
4. Code copies the driver fields straight into the ticket.

For example, the caller gives a door code. It goes into its own field. No later agent has to retell it,
so no later agent can drop it.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [typed message](../glossary.md#c-typed-message) | A message with named fields. Your code can check each one. | The order is a typed message. |
| [agent](../glossary.md#c-agent) | A model call with its own job and instructions. | The desk and the florist are each an agent. |
| [structured output](../glossary.md#c-structured-output) | A reply in a fixed shape that your code can read. The model fills in the fields. | The desk reply is structured output. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab inter-agent-communication naive
```

Expect: a Measure line that names correct fields on the driver's ticket. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 51<!-- from: docs/runs/inter-agent-communication.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab inter-agent-communication
```

Expect: the same two closing lines. The saved total for the pattern is 52<!-- from: docs/runs/inter-agent-communication.json#pattern.value -->.

Add `--case 2` or `--case 3` for other phone calls.

**Fix if stuck:** An error about an incomplete order means a field stayed empty. The code stops there on purpose.

### Step 3: Read the numbers

There are three phone calls. Code checks six ticket fields against what each caller said. Each
call runs three times. The most possible is 54.

| Version | Correct ticket fields |
| --- | --- |
| Notes passed along | 51<!-- from: docs/runs/inter-agent-communication.json#naive.value --> |
| One typed message | 52<!-- from: docs/runs/inter-agent-communication.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/inter-agent-communication.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/inter-agent-communication.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `missing_fields`. Make it return an empty list. Then run the test:

```bash
uv run pytest tests/promises/test_inter_agent_communication.py
```

Expect: the test fails, because an order with an empty field is now passed on.

**Fix if stuck:** If the test still passes, check that your edit is inside `missing_fields` in `src/agentic_patterns/patterns/p15_inter_agent_communication.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p15_inter_agent_communication.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p15_inter_agent_communication.py`. The promise test is `tests/promises/test_inter_agent_communication.py`. The saved numbers are in `docs/runs/inter-agent-communication.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The gain in the saved run is small, only one field. Plain notes got most fields right
too. A typed message cannot fix a field the desk heard wrong.

**Next:** Go to [Nest one workflow inside another](subgraphs.md). It puts a whole [workflow](../glossary.md#c-workflow) inside one step.
