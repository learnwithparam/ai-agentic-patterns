# Send through an outbox

## The problem

A farm group warns its members about weather. New forecasts arrive all day and all night. Many
of them repeat the same news.

The first try lets the model decide on each forecast, and code sends at once. A night warning
that could wait gets lost, since there is no place to hold it. The phone company also loses a
reply. The code tries again, and the farmer gets the same text twice.

## How it works

<!-- canvas -->
![Send weather texts through an outbox.](../images/canvas/outbox.svg)

Step through [Send weather texts through an outbox](https://canvas.learnwithparam.com/case.html#patterns-always-on/3) one part at a time.
<!-- /canvas -->

The model cannot send. It only judges how bad the news is and writes the words. Code puts the
text in an outbox.

1. The model says: act now, heads up, or ignore.
2. Code sets the send time. Danger goes now. A night heads up waits for morning.
3. Code gives each piece of news a message key. The same news cannot be added twice.
4. After a lost reply, code does a retry with the same key. The phone company drops the repeat.

For example, three forecasts say frost is coming. The farmer gets one heads up. A second text
comes only when it turns into a danger now.

### The flow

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

### Concepts

- The waiting list is an [outbox](../glossary.md#c-outbox).
- The name for one piece of news is a [message key](../glossary.md#c-message-key).
- Trying the send again is a [retry](../glossary.md#c-retry).

## Run it

```bash
uv run lab outbox naive
uv run lab outbox
```

The run prints what waits and what arrives. Add `--case 2` for a hail morning.

## Prove it

There are two days of forecasts. In both, one reply from the phone company is lost. Code counts
texts sent twice or at a wrong time, plus texts a farmer needed and never got.

| Version | Wrong or missing texts |
| --- | --- |
| Send at once | 6<!-- from: docs/runs/outbox.json#naive.value --> |
| Outbox | 2<!-- from: docs/runs/outbox.json#pattern.value --> |

Now break it. Open the pattern file and find `message_key`. Make it return a new random value each time. Then run the test:

```bash
uv run pytest tests/promises/test_outbox.py
```

The test fails, because the same news now goes out twice.

## Stuck points

- Hours count on from midnight, so hour 31 is seven the next morning.
- The message key only works if the phone company honors it. Check that for your provider.

## What to watch for

The model still picks the level. A wrong level sends a wrong text, on time and only once. Test
the levels on old forecasts before you trust them.

A message is known by its area, hazard and level, with no date. The same warning on a later
day would count as already sent. Add the date before you run this for real.

A new teammate should start quiet. Let it fill the outbox for a while before it may send.

## Where to go next

Go to [Run an always-on teammate](always-on-teammate.md). It puts the parts on one loop.
