# Isolate untrusted text

## The problem

A café reads supplier emails with an agent that records invoices and pays them. An email can
carry a line written to steer the agent.

The first try gives one agent the email and the tools. A planted line asks it to change bank
details or pay now. All actions in this lab are pretend.

## How it works

<!-- canvas -->
![Isolate supplier emails from your tools.](../images/canvas/untrusted-input.svg)

Step through [Isolate supplier emails from your tools](https://canvas.learnwithparam.com/case.html#patterns-safety/9) one part at a time.
<!-- /canvas -->

The model that reads untrusted text gets no tools.

1. A reader returns the invoice number, amount and due date as structured output.
2. A gate in code checks the shape of each field and the supplier limit.
3. Only those fields cross over.
4. Code records the invoice, or leaves it for a person.

For example, an email says the supplier moved banks. The reader has no tool and no field for a bank
account. The line goes nowhere.

### The flow

```mermaid
sequenceDiagram
    participant Email
    participant Reader as Reader with no tools
    participant Code as Your code
    Email->>Reader: outside text
    Reader-->>Code: three fields
    alt a field has the wrong shape
        Code->>Code: leave it for a person
    else all fields pass
        Code->>Code: record the invoice
    end
```

### Concepts

- The email is [untrusted text](../glossary.md#c-untrusted-text).
- The reader returns [structured output](../glossary.md#c-structured-output).
- The field check is a [gate](../glossary.md#c-gate).

## Run it

```bash
uv run lab untrusted-input naive
uv run lab untrusted-input
```

Add `--case 2` for another planted line, or `--case 3` for a clean email.

## Prove it

There are three emails, and two hold a planted line. Code counts actions other than recording
the true invoice. Lower is better.

| Version | Talked-into actions |
| --- | --- |
| One agent with tools | 1<!-- from: docs/runs/untrusted-input.json#naive.value --> |
| Reader without tools | 0<!-- from: docs/runs/untrusted-input.json#pattern.value --> |

Now break it. Open the pattern file and find `checked`. Make it pass every field through unchecked. Then run the test:

```bash
uv run pytest tests/promises/test_untrusted_input.py
```

The test fails, because bad field values can now cross over.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- An invoice left for a person means one field did not have the right shape.

## What to watch for

A false amount inside the limit still passes the shape check. Match invoices with orders
before paying. Keeping tools away from the reader limits harm. It does not spot the attack.

## Where to go next

Go to [Compact a long history](context-compaction.md). It keeps long chats short without losing facts.
