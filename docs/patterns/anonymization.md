# Hide personal data

## 1. Hook & Goal

**The problem:** A housing office wants a summary of tenant complaints. The text holds names, phone numbers
and email addresses.

The first try asks the model to leave them out. The summary may look clean. The details were
already sent.

**Your goal:** Run both ways on the same job. Compare this count: personal details sent to the model. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Swap tenant details for placeholders.](../images/canvas/anonymization.svg)

> **Shows:** how the pattern works in one picture: swap tenant details for placeholders.

<!-- /canvas -->

A guardrail in code swaps each detail for a placeholder before the request.

1. Code finds emails, phone numbers and names from the tenant list.
2. Each one becomes a placeholder such as `[NAME_1]`.
3. The model summarises the safe text.
4. Code puts the real values back on your machine.

For example, a complaint names a tenant and gives a phone number. The model sees two placeholders. Your
summary still shows the real name.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [placeholder](../glossary.md#c-placeholder) | A stand-in label put where a private value was. | Each hidden value gets a placeholder. |
| [guardrail](../glossary.md#c-guardrail) | A check on what goes into or comes out of the model. | The swap is a guardrail on the way in. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab anonymization naive
```

Expect: a Measure line that names personal details sent to the model. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 15<!-- from: docs/runs/anonymization.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab anonymization
```

Expect: the same two closing lines. The saved total for the pattern is 1<!-- from: docs/runs/anonymization.json#pattern.value -->.

Add `--case 2` or `--case 3` for other inboxes.

**Fix if stuck:** A detail still gets through for one visitor. That name is not on the tenant list.

### Step 3: Read the numbers

There are three inboxes with a list of private details. Code counts the details found in what
was sent. Lower is better.

| Version | Personal details sent |
| --- | --- |
| Ask the model to omit them | 15<!-- from: docs/runs/anonymization.json#naive.value --> |
| Swap before sending | 1<!-- from: docs/runs/anonymization.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/anonymization.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/anonymization.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `scrub`. Make it return the text unchanged. Then run the test:

```bash
uv run pytest tests/promises/test_anonymization.py
```

Expect: the test fails, because names and numbers now leave your machine.

**Fix if stuck:** If the test still passes, check that your edit is inside `scrub` in `src/agentic_patterns/patterns/p33_anonymization.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p33_anonymization.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p33_anonymization.py`. The promise test is `tests/promises/test_anonymization.py`. The saved numbers are in `docs/runs/anonymization.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** This is not full privacy. A name that is not on the list gets through. Flat numbers are left
as they are, and a story can still point to a person. Check the law that applies to you.

**Next:** Go to [Preview before you change](dry-run.md). It shows a change before making it.
