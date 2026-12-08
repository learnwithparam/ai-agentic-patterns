# Manage conversation memory

## 1. Hook & Goal

**The problem:** A diner books a table by chat. Early on, they name a food allergy. Then they chat about parking
and seats. At the end they ask what the table can eat.

The first try sends only the newest messages, to keep the cost low. The allergy was said long
ago, so it is gone. The list then offers dishes that could make someone ill.

**Your goal:** Run both ways on the same job. Compare this count: wrong dishes in the answer. Then break the guard and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Manage conversation memory.](../images/canvas/memory-management.svg)

> **Shows:** how the pattern works in one picture: manage conversation memory.

<!-- /canvas -->

Only the newest messages are sent. We call this the window. Before an old message leaves the
window, the model reads it for allergies. Your code stores them as memory.

1. When the window is full, read the oldest messages once.
2. Add what you found to the stored list. A guard only lets the list grow.
3. Send the stored list with the newest messages.

For example, the diner names peanut in the second message. Many messages later, the list still
says peanut.

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    Code->>Model: read the old messages for allergies
    Model-->>Code: allergies found
    Code->>Code: add them to the stored list
    alt a later reading finds nothing
        Code->>Code: keep every old allergy
    else it finds a new one
        Code->>Code: add the new one
    end
    Code->>Model: newest messages and the list
    Model-->>Code: safe dishes
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [window](../glossary.md#c-window) | The newest messages that are sent to the model. | The window is the part of the chat that is sent. |
| [memory](../glossary.md#c-memory) | Notes your code keeps and sends again later. | The stored allergy list is the memory. |
| [guard](../glossary.md#c-guard) | A check in code that stops a bad step. | The rule that the list only grows is a guard. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab memory-management naive
```

Expect: a Measure line that names wrong dishes in the answer. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 14<!-- from: docs/runs/memory-management.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab memory-management
```

Expect: the same two closing lines. The saved total for the pattern is 2<!-- from: docs/runs/memory-management.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** A dish may still be wrong. Read the printed list to see what was noted. The model can miss an allergy in a reading. The guard cannot add what was never found.

### Step 3: Read the numbers

There are three chats. Code knows the true allergies of each table. It counts wrong dishes. A
wrong dish is unsafe but listed, or safe but left out. Fewer is better.

| Version | Wrong dishes |
| --- | --- |
| Newest messages only | 14<!-- from: docs/runs/memory-management.json#naive.value --> |
| Window and memory | 2<!-- from: docs/runs/memory-management.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/memory-management.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/memory-management.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `keep_allergies`. Make it return only the new set. Then run the test:

```bash
uv run pytest tests/promises/test_memory_management.py
```

Expect: the test fails, because one empty reading now wipes the allergy.

**Fix if stuck:** If the test still passes, check that your edit is inside `keep_allergies` in `src/agentic_patterns/patterns/p08_memory_management.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p08_memory_management.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p08_memory_management.py`. The promise test is `tests/promises/test_memory_management.py`. The saved numbers are in `docs/runs/memory-management.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** Each reading is one more model call. Keep only [facts](../glossary.md#c-fact) that matter for the job. A person with a bad
allergy should still be asked again at the table.

**Next:** Go to [Learn from corrections](learning-adaptation.md). It keeps what a person fixes.
