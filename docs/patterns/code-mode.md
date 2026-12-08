# Write code that calls tools

## 1. Hook & Goal

**The problem:** A print shop must remind people who have not paid. It has rules on lateness, size, disputes and
holds.

The first try gives the model [tools](../glossary.md#c-tool) and lets it work one call at a time. Each turn sends the
whole history again. The tokens pile up.

**Your goal:** Run both ways on the same job. Compare this count: tokens used (wrong reminders add 10000). Then break the guard and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Write code that calls tools.](../images/canvas/code-mode.svg)

> **Shows:** how the pattern works in one picture: write code that calls tools.

<!-- /canvas -->

The model writes one program that calls the tools. This is code mode.

1. The model gets the tool names and writes a program.
2. The sandbox runs it. A reminder is only written down there, not sent.
3. A guard holds the whole rule: age, amount, disputes, holds, tone and repeats.
4. Only reminders that pass are sent.

For example, the program loops over every bill without another model call.

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    participant Runner as Sandbox
    Code->>Model: the rules and the tool names
    Model-->>Code: one program
    Code->>Runner: run it
    Runner-->>Code: reminders it wants to send
    alt a reminder is allowed
        Code->>Code: send it
    else the rule does not allow it
        Code->>Code: drop it
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [code mode](../glossary.md#c-code-mode) | The model writes one program that calls your tools. | Writing a program that calls tools is code mode. |
| [sandbox](../glossary.md#c-sandbox) | A closed place to run code, with strict limits. | The program runs in a sandbox. |
| [guard](../glossary.md#c-guard) | A check in code that stops a bad step. | The check before sending is a guard. |
| [tokens](../glossary.md#c-token) | A small piece of text that the model reads or writes. | Cost is counted in tokens. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab code-mode naive
```

Expect: a Measure line that names tokens used (wrong reminders add 10000). A line with the calls, tokens and cost follows. The saved total for this version is 49256<!-- from: docs/runs/code-mode.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab code-mode
```

Expect: the same two closing lines. The saved total for the pattern is 1766<!-- from: docs/runs/code-mode.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** A script error means the program guessed a field name. Give the exact shapes. A wrong rule in the program cannot send. It can still miss a bill that is due.

### Step 3: Read the numbers

There are three sets of bills. Code knows who should get a reminder and in which tone.
Both versions pass through the same guard, so a miss is the only way to be wrong. A wrong
set adds a penalty of 10000 to the tokens used. Lower is better.

In the saved run the first try
got one set wrong, so its total holds one penalty.

| Version | Tokens plus penalties |
| --- | --- |
| One call per step | 49256<!-- from: docs/runs/code-mode.json#naive.value --> |
| One program | 1766<!-- from: docs/runs/code-mode.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/code-mode.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/code-mode.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `allowed_sends`. Make it return every send it was given. Then run the test:

```bash
uv run pytest tests/promises/test_code_mode.py
```

Expect: the test fails, because reminders the rule forbids now go out.

**Fix if stuck:** If the test still passes, check that your edit is inside `allowed_sends` in `src/agentic_patterns/patterns/p51_code_mode.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p51_code_mode.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p51_code_mode.py`. The promise test is `tests/promises/test_code_mode.py`. The saved numbers are in `docs/runs/code-mode.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** You cannot see each step as it happens. Keep actions that change things out of the sandbox. Let
code check them after, as this lab does.

This rule is short enough for code alone. Use code mode when the steps need the model.

**Next:** Go to [Use a computer by its screen](computer-use.md). It works a program with no tools of its own.
