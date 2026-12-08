# Talk across agents with A2A

## 1. Hook & Goal

**The problem:** A shipper asks a freight partner for a price. The partner runs its own [agent](../glossary.md#c-agent). Some quotes
need time, some need an answer, and some are refused.

The first try sends the load and takes a price from the first reply. That reply may only be a
status note with a rough rate. The shipper then [plans](../glossary.md#c-plan) with the wrong figure.

**Your goal:** Run both ways on the same job. Compare this count: correct quotes. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Follow a partner task with A2A.](../images/canvas/a2a-protocol.svg)

> **Shows:** how the pattern works in one picture: follow a partner task with A2A.

<!-- /canvas -->

Both sides use the official A2A library. The partner is a real server on your own machine.
What it answers is fixed for each case, so runs can be compared.

1. Your code reads the partner's agent card.
2. It sends the load and gets a task with a task state.
3. It answers questions and asks again while work goes on.
4. It takes a price only from a completed task.

For example, the partner first says it is checking, and names a usual rate. That is not a quote. Code waits
until the task is completed.

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Partner
    Code->>Partner: read the agent card
    Code->>Partner: send the load
    Partner-->>Code: task and state
    loop until the state is final
        Code->>Partner: answer or check again
    end
    alt completed
        Code->>Code: take the price from the result
    else rejected or failed
        Code->>Code: quote nothing
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [agent card](../glossary.md#c-agent-card) | A small file that says what an agent can do. | The partner publishes an agent card. |
| [task state](../glossary.md#c-task-state) | A label for where a task is now, such as working or done. | Each reply holds a task state. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab a2a-protocol naive
```

Expect: a Measure line that names correct quotes. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 1<!-- from: docs/runs/a2a-protocol.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab a2a-protocol
```

Expect: the same two closing lines. The saved total for the pattern is 3<!-- from: docs/runs/a2a-protocol.json#pattern.value -->.

Add `--case 2` for a question, or `--case 3` for a refused load.

**Fix if stuck:** A message that the server did not start means your machine blocked the local port.

### Step 3: Read the numbers

There are three requests. A request counts when the price is right. A refused load must give
zero. The most possible is 3.

| Version | Correct quotes |
| --- | --- |
| Take the first reply | 1<!-- from: docs/runs/a2a-protocol.json#naive.value --> |
| Follow the task | 3<!-- from: docs/runs/a2a-protocol.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/a2a-protocol.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/a2a-protocol.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `finished`. Make it always say the task is over. Then run the test:

```bash
uv run pytest tests/promises/test_a2a_protocol.py
```

Expect: the test fails, because a status note is now treated as the final answer.

**Fix if stuck:** If the test still passes, check that your edit is inside `finished` in `src/agentic_patterns/patterns/p62_a2a_protocol.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p62_a2a_protocol.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p62_a2a_protocol.py`. The promise test is `tests/promises/test_a2a_protocol.py`. The saved numbers are in `docs/runs/a2a-protocol.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The model answers the partner's yes or no question, so check what it may promise. A real
partner needs sign in and longer waits between checks. This lab has neither. It also
does not use streams or push notices.

**Next:** Go to [Ask a person first](human-in-loop.md). It puts a person in front of risky actions.
