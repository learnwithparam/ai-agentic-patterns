# Separate events from facts

## The problem

A pet clinic keeps notes on a dog. Some notes say what is true now, like the food. Others say
what happened, like a sick visit.

The first try fetches notes that share words with the question. It may fetch old food, or miss
some visits. Then the count and the answer are wrong.

## How it works

<!-- canvas -->
![Separate events from facts.](../images/canvas/episodic-semantic-memory.svg)

Step through [Separate events from facts](https://canvas.learnwithparam.com/case.html#patterns-memory/8) one part at a time.
<!-- /canvas -->

The notes are sorted into two kinds. A fact is true until it changes. An event happened once.

1. The model sorts a few notes at a time.
2. For facts, code keeps the newest one. A guard stops an old note from winning.
3. For events, code keeps each date and counts them.

For example, the food changes during the year, and only the latest food stays. Both versions have
the same size limit.

### The flow

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    Code->>Model: sort these notes
    Model-->>Code: facts and events
    alt the fact is newer
        Code->>Code: replace the old fact
    else it is older
        Code->>Code: keep the newer fact
    end
    Code->>Code: count the events
    Code->>Model: memory and the question
    Model-->>Code: answer
```

### Concepts

- A [fact](../glossary.md#c-fact) is replaced when it changes.
- An [event](../glossary.md#c-event) is added to a list and counted.
- Both are kept as [memory](../glossary.md#c-memory).

## Run it

```bash
uv run lab episodic-semantic-memory naive
uv run lab episodic-semantic-memory
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are six questions about the dog. Code looks for the true answer in each reply. More is
better.

| Version | Correct answers |
| --- | --- |
| One pile of notes | 4<!-- from: docs/runs/episodic-semantic-memory.json#naive.value --> |
| Facts and events | 6<!-- from: docs/runs/episodic-semantic-memory.json#pattern.value --> |

Now break it. Open the pattern file and find `update_fact`. Make it always take the latest note it reads. Then run the test:

```bash
uv run pytest tests/promises/test_episodic_semantic_memory.py
```

The test fails, because an old note read late now replaces the new food.

## Stuck points

- A missing answer may mean the note was not sorted into either kind.
- New kinds of fact or event need to be added to the lists in the code.

## What to watch for

Sorting costs calls before anyone asks a question. It pays off when the notes are read many
times. Keep the first notes too, so you can sort them again.

## Where to go next

Go to [Link facts in a graph](graph-memory.md). Some answers need a chain of facts.
