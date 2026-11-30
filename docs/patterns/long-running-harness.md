# Resume long runs

## The problem

A museum has been given boxes of old photos. A model reads the note on the back of each one and
writes a catalogue record. The job runs for a long time, and the power can cut out.

The first try loops over the photos and saves the catalogue at the end. A cut near the end loses
every record. The run starts again, and you pay for the same photos twice.

## How it works

<!-- canvas -->
![Resume a long run after a crash.](../images/canvas/long-running-harness.svg)

Step through [Resume a long run after a crash](https://canvas.learnwithparam.com/case.html#patterns-context/4) one part at a time.
<!-- /canvas -->

Plain code around the model keeps track of the work. This is a harness.

1. At the start, the harness reads the progress file.
2. It lists the photos that have no record yet.
3. The model returns structured output for one photo.
4. The record is saved before the next photo starts.
5. After a restart, go back to step one.

For example, the power cuts out on the ninth photo. The first eight are on disk, so only four are
left to do.

### The flow

```mermaid
sequenceDiagram
    participant Harness
    participant Disk as Progress file
    participant Model
    Harness->>Disk: which photos are done
    Disk-->>Harness: saved records
    Harness->>Model: catalogue one photo
    Model-->>Harness: record
    alt the power fails before the save
        Harness->>Disk: restart and read again
    else the record is safe
        Harness->>Disk: write a new file and swap it in
    end
```

### Concepts

- The loop around the model is a [harness](../glossary.md#c-harness).
- It saves to a [progress file](../glossary.md#c-progress-file).
- Each record is [structured output](../glossary.md#c-structured-output).

## Run it

```bash
uv run lab long-running-harness naive
uv run lab long-running-harness
```

Add `--case 2` for a box with two power cuts, or `--case 3` for a farm box.

## Prove it

There are three boxes of photos. Both versions get the same cuts at the same calls. Code counts
photos sent to the model twice, plus any left without a record. Lower is better.

| Version | Paid for twice | All calls |
| --- | --- | --- |
| Save at the end | 24<!-- from: docs/runs/long-running-harness.json#naive.value --> | 55<!-- from: docs/runs/long-running-harness.json#naive.calls --> |
| Save after each photo | 4<!-- from: docs/runs/long-running-harness.json#pattern.value --> | 35<!-- from: docs/runs/long-running-harness.json#pattern.calls --> |

The count is not zero with the fix. A cut can fall after the reply and before the save.

Now break it. Open the pattern file and find `remaining`. Make it return every photo. Then run the
test:

```bash
uv run pytest tests/promises/test_long_running_harness.py
```

The test fails, because saved photos are sent to the model again.

## Stuck points

- Each run makes a new temporary folder. In real use, keep the file in a fixed place.
- A half written file can break the restart. That is why the code writes a new file first.

## What to watch for

The power cut here is pretend. It is an error raised in the code, not a killed process.

Saving per item fits work that splits into separate items. If a step sends an email, saving is
not enough. You also need to know whether it went out.

The records are not checked for truth. The measure only counts repeated and missing work.

## Where to go next

Go to [Queue events in an inbox](event-inbox.md). It handles work that arrives while you run.
