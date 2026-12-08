# Send through an outbox

## 1. Hook & Goal

**The problem:** A farm group warns its members about weather. New forecasts arrive all day and all night. Many
of them repeat the same news.

The first try lets the model decide on each forecast, and code sends at once. A night warning
that could wait gets lost, since there is no place to hold it. The phone company also loses a
reply. The code tries again, and the farmer gets the same text twice.

**Your goal:** Run both ways on the same job. Compare this count: wrong or missing texts. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Send weather texts through an outbox.](../images/canvas/outbox.svg)

> **Shows:** how the pattern works in one picture: send weather texts through an outbox.

<!-- /canvas -->

The model cannot send. It only judges how bad the news is and writes the words. Code puts the
text in an outbox.

1. The model says: act now, heads up, or ignore.
2. Code sets the send time. Danger goes now. A night heads up waits for morning.
3. Code gives each piece of news a message key. The same news cannot be added twice.
4. After a lost reply, code does a retry with the same key. The phone company drops the repeat.

For example, three forecasts say frost is coming. The farmer gets one heads up. A second text
comes only when it turns into a danger now.

```mermaid
sequenceDiagram
    participant Feed
    participant Code as Your code
    participant Model
    participant Outbox
    participant Phone
    Feed->>Code: a forecast
    Code->>Model: how bad is it
    Model-->>Code: level and words
    Code->>Outbox: save once, with a send time
    Outbox->>Phone: send with the message key
    alt the reply is lost
        Outbox->>Phone: send again with the same key
        Phone-->>Outbox: already delivered
    else the reply arrives
        Outbox->>Outbox: mark it sent
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [outbox](../glossary.md#c-outbox) | A saved list of messages waiting to go. Code decides when each one is sent. | The waiting list is an outbox. |
| [message key](../glossary.md#c-message-key) | A name that stays the same for the same news. It stops a second send. | The name for one piece of news is a message key. |
| [retry](../glossary.md#c-retry) | Trying a failed step again. It only helps when the fault can pass. | Trying the send again is a retry. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab outbox naive
```

Expect: a Measure line that names wrong or missing texts. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 6<!-- from: docs/runs/outbox.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab outbox
```

Expect: the same two closing lines. The saved total for the pattern is 2<!-- from: docs/runs/outbox.json#pattern.value -->.

The run prints what waits and what arrives. Add `--case 2` for a hail morning.

**Fix if stuck:** Hours count on from midnight, so hour 31 is seven the next morning. The message key only works if the phone company honors it. Check that for your provider.

### Step 3: Read the numbers

There are two days of forecasts. In both, one reply from the phone company is lost. Code counts
texts sent twice or at a wrong time, plus texts a farmer needed and never got.

| Version | Wrong or missing texts |
| --- | --- |
| Send at once | 6<!-- from: docs/runs/outbox.json#naive.value --> |
| Outbox | 2<!-- from: docs/runs/outbox.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/outbox.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/outbox.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `message_key`. Make it return a new random value each time. Then run the test:

```bash
uv run pytest tests/promises/test_outbox.py
```

Expect: the test fails, because the same news now goes out twice.

**Fix if stuck:** If the test still passes, check that your edit is inside `message_key` in `src/agentic_patterns/patterns/p58_outbox.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p58_outbox.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p58_outbox.py`. The promise test is `tests/promises/test_outbox.py`. The saved numbers are in `docs/runs/outbox.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The model still picks the level. A wrong level sends a wrong text, on time and only once. Test
the levels on old forecasts before you trust them.

A message is known by its area, hazard and level, with no date. The same warning on a later
day would count as already sent. Add the date before you run this for real.

A new teammate should start quiet. Let it fill the outbox for a while before it may send.

**Next:** Go to [Run an always-on teammate](always-on-teammate.md). It puts the parts on one loop.
