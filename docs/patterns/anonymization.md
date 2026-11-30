# Hide personal data

## The problem

A housing office wants a summary of tenant complaints. The text holds names, phone numbers
and email addresses.

The first try asks the model to leave them out. The summary may look clean. The details were
already sent.

## How it works

<!-- canvas -->
![Swap tenant details for placeholders.](../images/canvas/anonymization.svg)

Step through [Swap tenant details for placeholders](https://canvas.learnwithparam.com/case.html#patterns-safety/4) one part at a time.
<!-- /canvas -->

A guardrail in code swaps each detail for a placeholder before the request.

1. Code finds emails, phone numbers and names from the tenant list.
2. Each one becomes a placeholder such as `[NAME_1]`.
3. The model summarises the safe text.
4. Code puts the real values back on your machine.

For example, a complaint names a tenant and gives a phone number. The model sees two placeholders. Your
summary still shows the real name.

### The flow

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    Code->>Code: swap details for placeholders
    Code->>Model: safe text
    Model-->>Code: summary with placeholders
    Code->>Code: put the real values back
    alt a name is not on the list
        Code->>Model: it is sent as written
    end
```

### Concepts

- Each hidden value gets a [placeholder](../glossary.md#c-placeholder).
- The swap is a [guardrail](../glossary.md#c-guardrail) on the way in.

## Run it

```bash
uv run lab anonymization naive
uv run lab anonymization
```

Add `--case 2` or `--case 3` for other inboxes.

## Prove it

There are three inboxes with a list of private details. Code counts the details found in what
was sent. Lower is better.

| Version | Personal details sent |
| --- | --- |
| Ask the model to omit them | 15<!-- from: docs/runs/anonymization.json#naive.value --> |
| Swap before sending | 1<!-- from: docs/runs/anonymization.json#pattern.value --> |

Now break it. Open the pattern file and find `scrub`. Make it return the text unchanged. Then run the test:

```bash
uv run pytest tests/promises/test_anonymization.py
```

The test fails, because names and numbers now leave your machine.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- A detail still gets through for one visitor. That name is not on the tenant list.

## What to watch for

This is not full privacy. A name that is not on the list gets through. Flat numbers are left
as they are, and a story can still point to a person. Check the law that applies to you.

## Where to go next

Go to [Preview before you change](dry-run.md). It shows a change before making it.
