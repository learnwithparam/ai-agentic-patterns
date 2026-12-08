# Isolate work in subagents

## 1. Hook & Goal

**The problem:** A person is moving home and has quotes from four movers. Each quote is a long document with its
own rules and small print. An [agent](../glossary.md#c-agent) must find the cheapest one for this move. Then the person keeps
talking. They ask for a booking message, a packing [plan](../glossary.md#c-plan) and more.

The first try is one agent that opens all four quotes. Every page then sits in its history. It
carries all of that text into each later request, and you pay each time.

**Your goal:** Run both ways on the same job. Compare this count: [tokens](../glossary.md#c-token) used by all agents. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Isolate quote reading in subagents.](../images/canvas/subagent-isolation.svg)

> **Shows:** how the pattern works in one picture: isolate quote reading in subagents.

<!-- /canvas -->

The main agent does not read the quotes. It asks a helper about each one. The helper is a
subagent. This split is called context isolation.

1. The main agent names a mover.
2. A fresh subagent reads that one quote, and nothing else.
3. It returns structured output with its working, the price and a note.
4. A gate passes on only the price and a short note.
5. The main agent compares four small records and picks one.
6. Each later request carries those small records, not the four quotes.

For example, one quote has long terms about goods the crew will not carry. The subagent reads
them. The main agent never sees them.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [subagent](../glossary.md#c-subagent) | A helper with its own history and one narrow job. Only its result comes back. | The helper is a subagent. |
| [context isolation](../glossary.md#c-context-isolation) | Keeping the text of one task out of the history of another task. | Keeping each quote to itself is context isolation. |
| [structured output](../glossary.md#c-structured-output) | A reply in a fixed shape that your code can read. The model fills in the fields. | The record uses structured output. |
| [gate](../glossary.md#c-gate) | A check in code that work must pass. The model cannot talk its way past it. | The cut before it returns is a gate. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab subagent-isolation naive
```

Expect: a Measure line that names tokens used by all agents. A line with the calls, tokens and cost follows. The saved total for this version is 152280<!-- from: docs/runs/subagent-isolation.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab subagent-isolation
```

Expect: the same two closing lines. The saved total for the pattern is 81531<!-- from: docs/runs/subagent-isolation.json#pattern.value -->.

Add `--case 2` or `--case 3` for other moves. The outcome shows the pick, and whether it is the
cheapest one.

**Fix if stuck:** A subagent knows only what you send it. Send the move details with the quote. A tiny record can leave out what you need next. Pick the fields with care.

### Step 3: Read the numbers

There are three moves. In each, the agent picks a mover and then handles six more requests. Both
versions use the same talk. Code adds up the tokens of every agent, helpers included. Lower is
better.

| Version | Tokens used by all agents | Model calls |
| --- | --- | --- |
| One agent reads all | 152280<!-- from: docs/runs/subagent-isolation.json#naive.value --> | 27<!-- from: docs/runs/subagent-isolation.json#naive.calls --> |
| One subagent per quote | 81531<!-- from: docs/runs/subagent-isolation.json#pattern.value --> | 39<!-- from: docs/runs/subagent-isolation.json#pattern.calls --> |

The subagents make more calls but use fewer tokens. Each helper reads one quote once. The one
agent reads all four again at every later request.

This only pays off when the main agent has steps left. Each helper has its own instructions to
pay for. A talk with only one question would cost more with helpers.

Expect: the two numbers in the table are the totals saved in `docs/runs/subagent-isolation.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/subagent-isolation.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `short_record`. Make it return the whole report. Then
run the test:

```bash
uv run pytest tests/promises/test_subagent_isolation.py
```

Expect: the test fails, because the working and the long note now reach the main agent.

**Fix if stuck:** If the test still passes, check that your edit is inside `short_record` in `src/agentic_patterns/patterns/p53_subagent_isolation.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p53_subagent_isolation.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p53_subagent_isolation.py`. The promise test is `tests/promises/test_subagent_isolation.py`. The saved numbers are in `docs/runs/subagent-isolation.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** This pattern does not make the sums right. A subagent can price a quote wrong, and the main agent
cannot check it. The agent can also pick the wrong mover with either version.

The main agent only holds a short record. If a later question needs the small print, it must ask a
helper again. That costs another call.

Use it when the main agent runs for many steps, or when the text would crowd its [window](../glossary.md#c-window). For one
short job, read the text directly.

**Next:** Go to [Keep memory in files](file-memory.md). It keeps [facts](../glossary.md#c-fact) outside any one history.
