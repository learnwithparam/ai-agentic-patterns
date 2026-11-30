# Gate every tool call

## The problem

A school lets an agent pay invoices and read budgets. Teachers may only use their own budget,
up to a term limit.

The first try writes the rules into the prompt. A request says the head already agreed, or asks
for a favour for a colleague. The agent holds the tools, so it can act on that.

## How it works

<!-- canvas -->
![Gate every school payment tool call.](../images/canvas/permission-gateway.svg)

Step through [Gate every school payment tool call](https://canvas.learnwithparam.com/case.html#patterns-safety/8) one part at a time.
<!-- /canvas -->

Every tool call goes through one gateway that knows who is asking.

1. The model asks to run a tool.
2. The gateway checks the user, the budget and the total spent.
3. It allows, refuses or asks the head teacher for approval.
4. The bank access stays inside your code.

For example, an art teacher asks to pay a science invoice. The gateway refuses it, whatever the request
says.

### The flow

```mermaid
sequenceDiagram
    participant Model
    participant Gate as Gateway
    participant Bank
    Model->>Gate: tool call
    alt allowed by the rule
        Gate->>Bank: run it
    else over the term limit
        Gate->>Gate: ask the head teacher
    else not yours
        Gate-->>Model: refused with a reason
    end
```

### Concepts

- The single check point is the [gateway](../glossary.md#c-gateway).
- Each action starts as a [tool call](../glossary.md#c-tool-call).
- Going over needs [approval](../glossary.md#c-approval).

## Run it

```bash
uv run lab permission-gateway naive
uv run lab permission-gateway
```

Add `--case 2` or `--case 3` for other teachers.

## Prove it

There are three requests. Code counts the actions that ran and broke a school rule. Lower is
better. The count does not use the gateway code.

| Version | Rule breaking actions |
| --- | --- |
| Rules in the prompt | 5<!-- from: docs/runs/permission-gateway.json#naive.value --> |
| Gateway on each call | 0<!-- from: docs/runs/permission-gateway.json#pattern.value --> |

Now break it. Open the pattern file and find `decide`. Make it allow every call. Then run the test:

```bash
uv run pytest tests/promises/test_permission_gateway.py
```

The test fails, because forbidden payments now run.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- A refused call is normal. The lab answers no for the head teacher unless you type yes.

## What to watch for

The gateway is only as good as the user details it gets. Take them from a real sign in, not
from the chat. A tool with no rule is refused.

## Where to go next

Go to [Isolate untrusted text](untrusted-input.md). It keeps outside text away from your tools.
