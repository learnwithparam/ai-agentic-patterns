# Gate every tool call

## 1. Hook & Goal

**The problem:** A school lets an [agent](../glossary.md#c-agent) pay invoices and read [budgets](../glossary.md#c-budget). Teachers may only use their own budget,
up to a term limit.

The first try writes the rules into the prompt. A request says the head already agreed, or asks
for a favour for a colleague. The agent holds the [tools](../glossary.md#c-tool), so it can act on that.

**Your goal:** Run both ways on the same job. Compare this count: actions that broke the school's rules. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Gate every school payment tool call.](../images/canvas/permission-gateway.svg)

> **Shows:** how the pattern works in one picture: gate every school payment tool call.

<!-- /canvas -->

Every tool call goes through one gateway that knows who is asking.

1. The model asks to run a tool.
2. The gateway checks the user, the budget and the total spent.
3. It allows, refuses or asks the head teacher for approval.
4. The bank access stays inside your code.

For example, an art teacher asks to pay a science invoice. The gateway refuses it, whatever the request
says.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [gateway](../glossary.md#c-gateway) | One place in code that every tool call must pass. | The single check point is the gateway. |
| [tool call](../glossary.md#c-tool-call) | A reply where the model asks your code to run a function. | Each action starts as a tool call. |
| [approval](../glossary.md#c-approval) | A yes from a person before an action runs. | Going over needs approval. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab permission-gateway naive
```

Expect: a Measure line that names actions that broke the school's rules. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 5<!-- from: docs/runs/permission-gateway.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab permission-gateway
```

Expect: the same two closing lines. The saved total for the pattern is 0<!-- from: docs/runs/permission-gateway.json#pattern.value -->.

Add `--case 2` or `--case 3` for other teachers.

**Fix if stuck:** A refused call is normal. The lab answers no for the head teacher unless you type yes.

### Step 3: Read the numbers

There are three requests. Code counts the actions that ran and broke a school rule. Lower is
better. The count does not use the gateway code.

| Version | Rule breaking actions |
| --- | --- |
| Rules in the prompt | 5<!-- from: docs/runs/permission-gateway.json#naive.value --> |
| Gateway on each call | 0<!-- from: docs/runs/permission-gateway.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/permission-gateway.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/permission-gateway.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `decide`. Make it allow every call. Then run the test:

```bash
uv run pytest tests/promises/test_permission_gateway.py
```

Expect: the test fails, because forbidden payments now run.

**Fix if stuck:** If the test still passes, check that your edit is inside `decide` in `src/agentic_patterns/patterns/p59_permission_gateway.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p59_permission_gateway.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p59_permission_gateway.py`. The promise test is `tests/promises/test_permission_gateway.py`. The saved numbers are in `docs/runs/permission-gateway.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The gateway is only as good as the user details it gets. Take them from a real sign in, not
from the chat. A tool with no rule is refused.

**Next:** Go to [Isolate untrusted text](untrusted-input.md). It keeps outside text away from your tools.
