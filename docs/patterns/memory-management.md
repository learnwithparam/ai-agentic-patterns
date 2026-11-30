# Manage conversation memory

## The problem

A diner books a table by chat. Early on, they name a food allergy. Then they chat about parking
and seats. At the end they ask what the table can eat.

The first try sends only the newest messages, to keep the cost low. The allergy was said long
ago, so it is gone. The list then offers dishes that could make someone ill.

## How it works

<!-- canvas -->
![Manage conversation memory.](../images/canvas/memory-management.svg)

Step through [Manage conversation memory](https://canvas.learnwithparam.com/case.html#patterns-memory/1) one part at a time.
<!-- /canvas -->

Only the newest messages are sent. We call this the window. Before an old message leaves the
window, the model reads it for allergies. Your code stores them as memory.

1. When the window is full, read the oldest messages once.
2. Add what you found to the stored list. A guard only lets the list grow.
3. Send the stored list with the newest messages.

For example, the diner names peanut in the second message. Many messages later, the list still
says peanut.

### The flow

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

### Concepts

- The [window](../glossary.md#c-window) is the part of the chat that is sent.
- The stored allergy list is the [memory](../glossary.md#c-memory).
- The rule that the list only grows is a [guard](../glossary.md#c-guard).

## Run it

```bash
uv run lab memory-management naive
uv run lab memory-management
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are three chats. Code knows the true allergies of each table. It counts wrong dishes. A
wrong dish is unsafe but listed, or safe but left out. Fewer is better.

| Version | Wrong dishes |
| --- | --- |
| Newest messages only | 14<!-- from: docs/runs/memory-management.json#naive.value --> |
| Window and memory | 2<!-- from: docs/runs/memory-management.json#pattern.value --> |

Now break it. Open the pattern file and find `keep_allergies`. Make it return only the new set. Then run the test:

```bash
uv run pytest tests/promises/test_memory_management.py
```

The test fails, because one empty reading now wipes the allergy.

## Stuck points

- A dish may still be wrong. Read the printed list to see what was noted.
- The model can miss an allergy in a reading. The guard cannot add what was never found.

## What to watch for

Each reading is one more model call. Keep only facts that matter for the job. A person with a bad
allergy should still be asked again at the table.

## Where to go next

Go to [Learn from corrections](learning-adaptation.md). It keeps what a person fixes.
