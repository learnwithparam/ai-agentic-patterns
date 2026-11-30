# Route requests

## The problem

A gym gets messages from members all day. Each one is for one desk, such as billing or
classes. Every desk has its own rules.

The first try puts every desk's rules in one prompt. The model then reads all of them for every
message. You pay for each token it reads, even for rules it does not need.

## How it works

<!-- canvas -->
![Route each message to one desk.](../images/canvas/routing.svg)

Step through [Route each message to one desk](https://canvas.learnwithparam.com/case.html#patterns-foundations/2) one part at a time.
<!-- /canvas -->

A router picks the desk first. Only that desk's rules go with the message.

1. A short request reads the message and names one desk. It does not answer the member.
2. Code checks the name. A desk that does not exist goes to a person.
3. A second request reads only that desk's rules and writes the reply.

For example, a member says the money was taken twice. Only the billing rules are loaded.

### The flow

```mermaid
sequenceDiagram
    participant Gym as Your code
    participant Model
    Gym->>Model: which desk is this for
    Model-->>Gym: desk name
    alt the desk exists
        Gym->>Model: reply using these rules
        Model-->>Gym: reply
    else the desk does not exist
        Gym->>Gym: give it to a person
    end
```

### Concepts

- A [router](../glossary.md#c-router) is the step that picks the desk.
- A [token](../glossary.md#c-token) is what you pay for.

## Run it

```bash
uv run lab routing naive
uv run lab routing
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

The gym has three member messages. Code adds up the input tokens. A wrong desk adds a large charge.

| Version | Tokens read |
| --- | --- |
| One prompt with every rule | 4,085<!-- from: docs/runs/routing.json#naive.value --> |
| Pick a desk first | 1,953<!-- from: docs/runs/routing.json#pattern.value --> |

Now break it. Open the pattern file and find `safe_desk`. Make it return the name it was given. Then
run the test:

```bash
uv run pytest tests/promises/test_routing.py
```

The test fails, because a made up desk is no longer sent to a person.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- If a reply goes to a person, the model named a desk that does not exist. That is on purpose.

## What to watch for

This makes two calls for each message, so it can be slower. It saves money only when the
rules are long. With a few lines of rules, one prompt is fine.

A wrong pick means the reply uses the wrong rules. Test the pick on real messages.

## Where to go next

Go to [Run calls in parallel](parallelization.md). It runs jobs side by side.
