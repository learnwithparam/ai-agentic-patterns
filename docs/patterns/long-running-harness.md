# Resume long runs

## 1. Hook & Goal

**The problem:** A museum has been given boxes of old photos. A model reads the note on the back of each one and
writes a catalogue record. The job runs for a long time, and the process can be killed.

The first try loops over the photos and saves the catalogue at the end. A kill near the end loses
every record. The run starts again, and you pay for the same photos twice.

**Your goal:** Run both ways on the same job. Compare this count: photos paid for twice. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Resume a long run after a crash.](../images/canvas/long-running-harness.svg)

> **Shows:** how the pattern works in one picture: resume a long run after a crash.

<!-- /canvas -->

Plain code around the model keeps track of the work. This is a harness. The work runs in its
own process.

1. At the start, the new process reads the progress file.
2. It lists the photos that have no record yet.
3. The model returns structured output for one photo.
4. The record is saved before the next photo starts.
5. If the process is killed, the harness starts a new one at step one.

For example, the process is killed on the ninth photo. The first eight are on disk, so only four
are left to do.

```mermaid
sequenceDiagram
    participant Harness
    participant Disk as Progress file
    participant Model
    Harness->>Disk: which photos are done
    Disk-->>Harness: saved records
    Harness->>Model: catalogue one photo
    Model-->>Harness: record
    alt the process is killed before the save
        Harness->>Disk: start a new process and read again
    else the record is safe
        Harness->>Disk: write a new file and swap it in
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [harness](../glossary.md#c-harness) | The plain code around a model that runs the loop. It decides what to do next and what to save. | The loop around the model is a harness. |
| [progress file](../glossary.md#c-progress-file) | A file that records which parts of a long job are done. | It saves to a progress file. |
| [structured output](../glossary.md#c-structured-output) | A reply in a fixed shape that your code can read. The model fills in the fields. | Each record is structured output. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab long-running-harness naive
```

Expect: a Measure line that names photos paid for twice. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 24<!-- from: docs/runs/long-running-harness.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab long-running-harness
```

Expect: the same two closing lines. The saved total for the pattern is 4<!-- from: docs/runs/long-running-harness.json#pattern.value -->.

Add `--case 2` for a box with two kills, or `--case 3` for a farm box.

**Fix if stuck:** Each run makes a new temporary folder. In real use, keep the file in a fixed place. A half written file can break the restart. That is why the code writes a new file first.

### Step 3: Read the numbers

There are three boxes of photos. Both versions are killed at the same calls. Code counts
photos sent to the model twice, plus any left without a record. Lower is better.

| Version | Paid for twice | All calls |
| --- | --- | --- |
| Save at the end | 24<!-- from: docs/runs/long-running-harness.json#naive.value --> | 55<!-- from: docs/runs/long-running-harness.json#naive.calls --> |
| Save after each photo | 4<!-- from: docs/runs/long-running-harness.json#pattern.value --> | 35<!-- from: docs/runs/long-running-harness.json#pattern.calls --> |

The count is not zero with the fix. A kill can fall after the reply and before the save.

Expect: the two numbers in the table are the totals saved in `docs/runs/long-running-harness.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/long-running-harness.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `remaining`. Make it return every photo. Then run the
test:

```bash
uv run pytest tests/promises/test_long_running_harness.py
```

Expect: the test fails, because saved photos are sent to the model again.

**Fix if stuck:** If the test still passes, check that your edit is inside `remaining` in `src/agentic_patterns/patterns/p55_long_running_harness.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p55_long_running_harness.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p55_long_running_harness.py`. The promise test is `tests/promises/test_long_running_harness.py`. The saved numbers are in `docs/runs/long-running-harness.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The kill is real, but its timing is chosen, so runs can be compared. The lab needs macOS or
Linux. The parent process pays for the calls, so its count survives the kill.

Saving per item fits work that splits into separate items. If a step sends an email, saving is
not enough. You also need to know whether it went out.

The records are not checked for truth. The measure only counts repeated and missing work.

**Next:** Go to [Queue events in an inbox](event-inbox.md). It handles work that arrives while you run.
