# Keep memory in files

## The problem

A home owner is renovating. Over many weeks they tell the assistant colours, codes, sizes and
names. Each talk starts fresh, so the assistant must save notes.

The first try keeps one note and rewrites it after each talk. The note is pasted into every
question, so it must stay small. It fills up, and exact details fall out.

## How it works

<!-- canvas -->
![Keep memory in small files.](../images/canvas/file-memory.svg)
<!-- /canvas -->

The notes are split into many small files. Each one is a memory file.

1. After each talk, one call sees the memory index: file names and one line each.
2. The model sends back new facts, each with a file name.
3. Code adds each fact to the end of its file. Old lines are never rewritten.
4. A gate refuses a bad file name or an oversized file. A full file carries on in a new part.
5. For a question, the model picks files from the index. Then it answers from those files only.

For example, the worktop changes from oak to quartz. A new line says so. The older line stays,
and the later line wins.

### The flow

```mermaid
sequenceDiagram
    participant Owner
    participant Model
    participant Files as Your code and files
    Owner->>Model: new facts
    Files-->>Model: the index only
    Model->>Files: lines to add
    alt the write is not allowed
        Files-->>Files: refused and shown on screen
    else it is allowed
        Files-->>Files: added to the end
    end
    Owner->>Model: a question
    Model->>Files: names of files to open
    Files-->>Model: those files only
    Model-->>Owner: answer
```

### Concepts

- Each topic has its own [memory file](../glossary.md#c-memory-file).
- The list of files is the [memory index](../glossary.md#c-memory-index).
- Every write goes through a [gate](../glossary.md#c-gate).

## Run it

```bash
uv run lab file-memory naive
uv run lab file-memory
```

Add `--case 2` for a flat instead of a house. The screen shows the index and any refused write.

## Prove it

There are two homes, with many talks each and then 15 questions. One note may hold 700
characters. A memory file may hold the same. Code checks each answer, out of 30.

A long single note gets up to three requests to shorten it. Then code cuts the rest.

| Version | Right answers | Tokens used |
| --- | --- | --- |
| One rewritten note | 17<!-- from: docs/runs/file-memory.json#naive.value --> | 66019<!-- from: docs/runs/file-memory.json#naive.tokens --> |
| Files and an index | 28<!-- from: docs/runs/file-memory.json#pattern.value --> | 31732<!-- from: docs/runs/file-memory.json#pattern.tokens --> |

The files answer more questions with fewer tokens. A question sends only a few small files. A
talk is filed in one call, and no old note is rewritten.

Now break it. Open the pattern file and find `refuse_write`. Make it return nothing. Then run the
test:

```bash
uv run pytest tests/promises/test_file_memory.py
```

The test fails, because the model can now write outside its folder.

## Stuck points

- A vague line in the index means the wrong file is opened. Ask for a clear one.
- A reply that breaks the line format is skipped. Check the file list on screen.

## What to watch for

A bigger single note might also do well here. That was not measured. It would cost more on every
talk as the job grows.

Old facts are never removed, so files only grow. A long running system needs a tidy step.

Some answers are still missed. The fact may sit in a file the model did not pick.

## Where to go next

Go to [Resume long runs](long-running-harness.md). It uses a file to survive a crash.
