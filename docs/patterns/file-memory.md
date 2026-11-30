# Keep memory in files

## The problem

A home owner is renovating. Over many weeks they tell the assistant colours, codes, sizes and
names. Each talk starts fresh, so the assistant must save notes.

The first try keeps one note and rewrites it after each talk. The note is pasted into every
question, so it must stay small. It fills up, and exact details fall out.

## How it works

<!-- canvas -->
![Keep memory in small files.](../images/canvas/file-memory.svg)

Step through [Keep memory in small files](https://canvas.learnwithparam.com/case.html#patterns-context/3) one part at a time.
<!-- /canvas -->

The notes are split into many small files. Each one is a memory file.

1. Each talk starts with only the memory index: file names and one line each.
2. The model uses a tool call to read the file it needs.
3. It writes the file back with the new facts.
4. A gate refuses a bad file name or an oversized note. It also refuses to replace an unread file.

For example, the worktop changes from oak to quartz. The model reads the kitchen file, changes
that line and saves it. The other files are not touched.

### The flow

```mermaid
sequenceDiagram
    participant Owner
    participant Model
    participant Files as Your code and files
    Owner->>Model: new facts or a question
    Files-->>Model: the index only
    Model->>Files: read one file
    Files-->>Model: its notes
    Model->>Files: write the file
    alt the write is not allowed
        Files-->>Model: refused, with the reason
        Model->>Files: read, tidy or split, then write
    else it is allowed
        Files-->>Model: saved
    end
    Model-->>Owner: answer
```

### Concepts

- Each topic has its own [memory file](../glossary.md#c-memory-file).
- The list of files is the [memory index](../glossary.md#c-memory-index).
- Reading and writing happen through a [gate](../glossary.md#c-gate).

## Run it

```bash
uv run lab file-memory naive
uv run lab file-memory
```

Add `--case 2` for a flat instead of a house. The screen shows each refused write.

## Prove it

There are two homes, with many talks each and then 15 questions. One note may hold 700
characters. A memory file may hold the same. Code checks each answer, out of 30.

A long single note gets up to three requests to shorten it. Then code cuts the rest.

| Version | Right answers | Tokens used |
| --- | --- | --- |
| One rewritten note | 18<!-- from: docs/runs/file-memory.json#naive.value --> | 71958<!-- from: docs/runs/file-memory.json#naive.tokens --> |
| Files and an index | 30<!-- from: docs/runs/file-memory.json#pattern.value --> | 215001<!-- from: docs/runs/file-memory.json#pattern.tokens --> |

Memory files cost far more tokens here. You pay that to keep the details.

Now break it. Open the pattern file and find `refuse_write`. Make it return nothing. Then run the
test:

```bash
uv run pytest tests/promises/test_file_memory.py
```

The test fails, because the model can now write outside its folder.

## Stuck points

- If the model puts all facts in one file, it hits the limit. The reply tells it to split.
- A vague line in the index means the wrong file is opened. Ask for a clear one.

## What to watch for

The whole point is that files can hold more than one note. A bigger single note might also do
well here. That was not measured. It would cost more on every talk as the job grows.

The gate cannot tell if a rewrite lost a fact. Keep a copy of old files if that matters.

## Where to go next

Go to [Resume long runs](long-running-harness.md). It uses a file to survive a crash.
