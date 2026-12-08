# Reason with observations

## 1. Hook & Goal

**The problem:** A pharmacy parcel never reached the patient. Records point to other records, such as a
driver log or a swap note.

The first try has the same tool and the same step limit. It looks things up without saying why.
It gets no nudge when it repeats itself. We wanted to see if reasons help.

**Your goal:** Run both ways on the same job. Compare this count: deliveries traced to the right place. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Trace a lost parcel one record at a time.](../images/canvas/react.svg)

> **Shows:** how the pattern works in one picture: trace a lost parcel one record at a time.

<!-- /canvas -->

This is ReAct, an agent loop. The model gives a reason, uses a lookup tool and reads the result.

1. The model says why it wants a record, then asks for it.
2. Code returns the record. This is the observation.
3. The model reads it and picks the next lookup.
4. A repeat lookup gets a nudge, so the loop moves on.

For example, the driver log names a swap note. Only then can the model ask for it.

```mermaid
sequenceDiagram
    participant App as Your code
    participant Model
    loop until it can answer
        Model->>App: reason and lookup
        alt the record is new
            App-->>Model: the record
        else it was read before
            App-->>Model: look somewhere new
        end
    end
    Model-->>App: where the parcel is
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [agent loop](../glossary.md#c-agent-loop) | The model asks for tools, again and again, until it can answer. | An agent loop repeats think and act. |
| [observation](../glossary.md#c-observation) | What comes back to the model after a move. | An observation is what comes back from a move. |
| [tool](../glossary.md#c-tool) | A job in your code that the model may ask you to run. | The lookup is a tool. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab react naive
```

Expect: a Measure line that names deliveries traced to the right place. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 3<!-- from: docs/runs/react.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab react
```

Expect: the same two closing lines. The saved total for the pattern is 3<!-- from: docs/runs/react.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** If you see "no answer within the step limit", the trail ran past the limit.

### Step 3: Read the numbers

There are three lost parcels. Code checks that the answer names the true place.

| Version | Parcels traced |
| --- | --- |
| Act only | 3<!-- from: docs/runs/react.json#naive.value --> |
| Reason, then act | 3<!-- from: docs/runs/react.json#pattern.value --> |

The pattern did not win. Both versions traced every parcel.

Expect: the two numbers in the table are the totals saved in `docs/runs/react.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/react.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `observe`. Make it return the record every time. Then
run the test:

```bash
uv run pytest tests/promises/test_react.py
```

Expect: the test fails, because the same record can be read again with no nudge.

**Fix if stuck:** If the test still passes, check that your edit is inside `observe` in `src/agentic_patterns/patterns/p34_react.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p34_react.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p34_react.py`. The promise test is `tests/promises/test_react.py`. The saved numbers are in `docs/runs/react.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** These trails are clear, with each record naming the next. A messy trail may treat the two
versions differently. That was not measured.

Every turn sends the history again, so long trails cost more.

**Next:** Go to [Verify every step](pev.md). It checks that each move really worked.
