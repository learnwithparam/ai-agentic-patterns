# Route requests

## 1. Hook & Goal

**The problem:** A gym gets messages from members all day. Each one is for one desk, such as billing or
classes. Every desk has its own rules.

The first try puts every desk's rules in one prompt. The model then reads all of them for every
message. You pay for each token it reads, even for rules it does not need.

**Your goal:** Run both ways on the same job. Compare this count: tokens the model had to read. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Route each message to one desk.](../images/canvas/routing.svg)

> **Shows:** how the pattern works in one picture: route each message to one desk.

<!-- /canvas -->

A router picks the desk first. Only that desk's rules go with the message.

1. A short request reads the message and names one desk. It does not answer the member.
2. Code checks the name. A desk that does not exist goes to a person.
3. A second request reads only that desk's rules and writes the reply.

For example, a member says the money was taken twice. Only the billing rules are loaded.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [router](../glossary.md#c-router) | A step that picks where a job should go. It does not do the job. | A router is the step that picks the desk. |
| [token](../glossary.md#c-token) | A small piece of text that the model reads or writes. | A token is what you pay for. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab routing naive
```

Expect: a Measure line that names tokens the model had to read. A line with the calls, tokens and cost follows. The saved total for this version is 4,085<!-- from: docs/runs/routing.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab routing
```

Expect: the same two closing lines. The saved total for the pattern is 1,953<!-- from: docs/runs/routing.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** A reply to a person means the model named a desk that is not there. That is on purpose.

### Step 3: Read the numbers

The gym has three member messages. Code adds up the input tokens. A wrong desk adds a large charge.

| Version | Tokens read |
| --- | --- |
| One prompt with every rule | 4,085<!-- from: docs/runs/routing.json#naive.value --> |
| Pick a desk first | 1,953<!-- from: docs/runs/routing.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/routing.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/routing.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `safe_desk`. Make it return the name it was given. Then
run the test:

```bash
uv run pytest tests/promises/test_routing.py
```

Expect: the test fails, because a made up desk is no longer sent to a person.

**Fix if stuck:** If the test still passes, check that your edit is inside `safe_desk` in `src/agentic_patterns/patterns/p02_routing.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p02_routing.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p02_routing.py`. The promise test is `tests/promises/test_routing.py`. The saved numbers are in `docs/runs/routing.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** This makes two calls for each message, so it can be slower. It saves money only when the
rules are long. With a few lines of rules, one prompt is fine.

A wrong pick means the reply uses the wrong rules. Test the pick on real messages.

**Next:** Go to [Run calls in parallel](parallelization.md). It runs jobs side by side.
