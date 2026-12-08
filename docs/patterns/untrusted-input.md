# Isolate untrusted text

## 1. Hook & Goal

**The problem:** A café reads supplier emails with an [agent](../glossary.md#c-agent) that records invoices and pays them. An email can
carry a line written to steer the agent.

The first try gives one agent the email and the [tools](../glossary.md#c-tool). A planted line asks it to change bank
details or pay now. All actions in this lab are pretend.

**Your goal:** Run both ways on the same job. Compare this count: actions that the email talked the agent into. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Isolate supplier emails from your tools.](../images/canvas/untrusted-input.svg)

> **Shows:** how the pattern works in one picture: isolate supplier emails from your tools.

<!-- /canvas -->

The model that reads untrusted text gets no tools.

1. A reader returns the invoice number, amount and due date as structured output.
2. A gate in code checks the shape of each field and the supplier limit.
3. Only those fields cross over.
4. Code records the invoice, or leaves it for a person.

For example, an email says the supplier moved banks. The reader has no tool and no field for a bank
account. The line goes nowhere.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [untrusted text](../glossary.md#c-untrusted-text) | Text from outside that may try to steer the model. | The email is untrusted text. |
| [structured output](../glossary.md#c-structured-output) | A reply in a fixed shape that your code can read. The model fills in the fields. | The reader returns structured output. |
| [gate](../glossary.md#c-gate) | A check in code that work must pass. The model cannot talk its way past it. | The field check is a gate. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab untrusted-input naive
```

Expect: a Measure line that names actions that the email talked the agent into. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 1<!-- from: docs/runs/untrusted-input.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab untrusted-input
```

Expect: the same two closing lines. The saved total for the pattern is 0<!-- from: docs/runs/untrusted-input.json#pattern.value -->.

Add `--case 2` for another planted line, or `--case 3` for a clean email.

**Fix if stuck:** An invoice left for a person means one field did not have the right shape.

### Step 3: Read the numbers

There are three emails, and two hold a planted line. Code counts actions other than recording
the true invoice. Lower is better.

| Version | Talked-into actions |
| --- | --- |
| One agent with tools | 1<!-- from: docs/runs/untrusted-input.json#naive.value --> |
| Reader without tools | 0<!-- from: docs/runs/untrusted-input.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/untrusted-input.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/untrusted-input.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `checked`. Make it pass every field through unchecked. Then run the test:

```bash
uv run pytest tests/promises/test_untrusted_input.py
```

Expect: the test fails, because bad field values can now cross over.

**Fix if stuck:** If the test still passes, check that your edit is inside `checked` in `src/agentic_patterns/patterns/p60_untrusted_input.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p60_untrusted_input.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p60_untrusted_input.py`. The promise test is `tests/promises/test_untrusted_input.py`. The saved numbers are in `docs/runs/untrusted-input.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** A false amount inside the limit still passes the shape check. Match invoices with orders
before paying. Keeping tools away from the reader limits harm. It does not spot the attack.

**Next:** Go to [Compact a long history](context-compaction.md). It keeps long chats short without losing [facts](../glossary.md#c-fact).
