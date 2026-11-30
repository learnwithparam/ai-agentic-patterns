# Isolate work in subagents

## The problem

A person is moving home and has quotes from four movers. Each quote is a long document with its
own rules and small print. An agent must find the cheapest one for this move.

The first try is one agent that opens all four quotes. Every page then sits in its history. It
carries all of that text into each later step, and you pay each time.

## How it works

<!-- canvas -->
![Isolate quote reading in subagents.](../images/canvas/subagent-isolation.svg)
<!-- /canvas -->

The main agent does not read the quotes. It asks a helper about each one. The helper is a
subagent. This split is called context isolation.

1. The main agent names a mover.
2. A fresh subagent reads that one quote, and nothing else.
3. It returns structured output with its working, the price and a note.
4. A gate passes on only the price and a short note.
5. The main agent compares four small records and picks one.

For example, one quote has long terms about goods the crew will not carry. The subagent reads
them. The main agent never sees them.

### The flow

```mermaid
sequenceDiagram
    participant Lead as Main agent
    participant Code
    participant Helper as Subagent
    Lead->>Code: check this mover
    alt the mover name is unknown
        Code-->>Lead: no such mover
    else the mover is on the list
        Code->>Helper: one quote and the move
        Helper-->>Code: working, price and note
        Code-->>Lead: price and short note only
    end
    Lead->>Code: recommend one
```

### Concepts

- The helper is a [subagent](../glossary.md#c-subagent).
- Keeping each quote to itself is [context isolation](../glossary.md#c-context-isolation).
- The record uses [structured output](../glossary.md#c-structured-output).
- The cut before it returns is a [gate](../glossary.md#c-gate).

## Run it

```bash
uv run lab subagent-isolation naive
uv run lab subagent-isolation
```

Add `--case 2` or `--case 3` for other moves. The outcome shows the pick, and whether it is the
cheapest one.

## Prove it

There are three moves. Both versions use the same loop. Code adds up the input tokens of the main
agent only. Lower is better.

| Version | Main agent read | All agents used |
| --- | --- | --- |
| One agent reads all | 16333<!-- from: docs/runs/subagent-isolation.json#naive.value --> | 18934<!-- from: docs/runs/subagent-isolation.json#naive.tokens --> |
| One subagent per quote | 5583<!-- from: docs/runs/subagent-isolation.json#pattern.value --> | 25767<!-- from: docs/runs/subagent-isolation.json#pattern.tokens --> |

Read both columns. The main agent stays small. The total goes up. Each helper reads a quote
and pays for its own instructions.

For a job with one question, that extra cost does not come back. It can come back when the main
agent has many steps left, since every step sends its history again.

Now break it. Open the pattern file and find `short_record`. Make it return the whole report. Then
run the test:

```bash
uv run pytest tests/promises/test_subagent_isolation.py
```

The test fails, because the working and the long note now reach the main agent.

## Stuck points

- A subagent knows only what you send it. Send the move details with the quote.
- A tiny record can leave out what you need next. Pick the fields with care.

## What to watch for

This pattern does not make the sums right. While we built this page, both versions picked the
wrong mover at times. A subagent can price a quote wrong, and the main agent cannot check it. It
also costs more calls.

Use it when the main agent runs for many steps, or when the text would crowd its window. For one
short job, read the text directly.

## Where to go next

Go to [Keep memory in files](file-memory.md). It keeps facts outside any one history.
