# Keep memory in files

## 1. Hook & Goal

**The problem:** A home owner is renovating. Over many weeks they tell the assistant colours, codes, sizes and
names. Each talk starts fresh, so the assistant must save notes.

The first try keeps one note and rewrites it after each talk. The note is pasted into every
question, so it must stay small. It fills up, and exact details fall out.

**Your goal:** Run both ways on the same job. Compare this count: questions answered right. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Keep memory in small files.](../images/canvas/file-memory.svg)

> **Shows:** how the pattern works in one picture: keep memory in small files.

<!-- /canvas -->

The notes are split into many small files. Each one is a memory file.

1. After each talk, one call sees the memory index: file names and one line each.
2. The model sends back new [facts](../glossary.md#c-fact), each with a file name.
3. Code adds each fact to the end of its file. Old lines are never rewritten.
4. A gate refuses a bad file name or an oversized file. A full file carries on in a new part.
5. For a question, the model picks files from the index. Then it answers from those files only.

For example, the worktop changes from oak to quartz. A new line says so. The older line stays,
and the later line wins.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [memory file](../glossary.md#c-memory-file) | A small file of notes that the model writes and reads later. It stays after the talk ends. | Each topic has its own memory file. |
| [memory index](../glossary.md#c-memory-index) | A short list that names each memory file and says what it holds. | The list of files is the memory index. |
| [gate](../glossary.md#c-gate) | A check in code that work must pass. The model cannot talk its way past it. | Every write goes through a gate. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab file-memory naive
```

Expect: a Measure line that names questions answered right. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 17<!-- from: docs/runs/file-memory.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab file-memory
```

Expect: the same two closing lines. The saved total for the pattern is 28<!-- from: docs/runs/file-memory.json#pattern.value -->.

Add `--case 2` for a flat instead of a house. The screen shows the index and any refused write.

**Fix if stuck:** A vague line in the index means the wrong file is opened. Ask for a clear one. A reply that breaks the line format is skipped. Check the file list on screen.

### Step 3: Read the numbers

There are two homes, with many talks each and then 15 questions. One note may hold 700
characters. A memory file may hold the same. Code checks each answer, out of 30.

A long single note gets up to three requests to shorten it. Then code cuts the rest.

| Version | Right answers | Tokens used |
| --- | --- | --- |
| One rewritten note | 17<!-- from: docs/runs/file-memory.json#naive.value --> | 66019<!-- from: docs/runs/file-memory.json#naive.tokens --> |
| Files and an index | 28<!-- from: docs/runs/file-memory.json#pattern.value --> | 31732<!-- from: docs/runs/file-memory.json#pattern.tokens --> |

The files answer more questions with fewer tokens. A question sends only a few small files. A
talk is filed in one call, and no old note is rewritten.

Expect: the two numbers in the table are the totals saved in `docs/runs/file-memory.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/file-memory.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `refuse_write`. Make it return nothing. Then run the
test:

```bash
uv run pytest tests/promises/test_file_memory.py
```

Expect: the test fails, because the model can now write outside its folder.

**Fix if stuck:** If the test still passes, check that your edit is inside `refuse_write` in `src/agentic_patterns/patterns/p54_file_memory.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p54_file_memory.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p54_file_memory.py`. The promise test is `tests/promises/test_file_memory.py`. The saved numbers are in `docs/runs/file-memory.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** A bigger single note might also do well here. That was not measured. It would cost more on every
talk as the job grows.

Old facts are never removed, so files only grow. A long running system needs a tidy step.

Some answers are still missed. The fact may sit in a file the model did not pick.

**Next:** Go to [Resume long runs](long-running-harness.md). It uses a file to survive a crash.
