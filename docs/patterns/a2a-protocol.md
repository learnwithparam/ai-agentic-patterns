# Talk across agents with A2A

## The problem

A shipper asks a freight partner for a price. The partner runs its own agent. Some quotes
need time, some need an answer, and some are refused.

The first try sends the load and takes a price from the first reply. That reply may only be a
status note with a rough rate. The shipper then plans with the wrong figure.

## How it works

<!-- canvas -->
![Follow a partner task with A2A.](../images/canvas/a2a-protocol.svg)

Step through [Follow a partner task with A2A](https://canvas.learnwithparam.com/case.html#patterns-agents/7) one part at a time.
<!-- /canvas -->

The two sides follow a small teaching version of the A2A shape. It is not the full
protocol. The partner here is a local server on your machine.

1. Your code reads the partner's agent card.
2. It sends the load and gets a task with a task state.
3. It answers questions and asks again while work goes on.
4. It takes a price only from a completed task.

For example, the partner first says it is checking, and names a usual rate. That is not a quote. Code waits
until the task is completed.

### The flow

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

### Concepts

- The partner publishes an [agent card](../glossary.md#c-agent-card).
- Each reply holds a [task state](../glossary.md#c-task-state).

## Run it

```bash
uv run lab a2a-protocol naive
uv run lab a2a-protocol
```

Add `--case 2` for a question, or `--case 3` for a refused load.

## Prove it

There are three requests. A request counts when the price is right. A refused load must give
zero. The most possible is 3.

| Version | Correct quotes |
| --- | --- |
| Take the first reply | 0<!-- from: docs/runs/a2a-protocol.json#naive.value --> |
| Follow the task | 3<!-- from: docs/runs/a2a-protocol.json#pattern.value --> |

Now break it. Open the pattern file and find `finished`. Make it always say the task is over. Then run the test:

```bash
uv run pytest tests/promises/test_a2a_protocol.py
```

The test fails, because a status note is now treated as the final answer.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- A port error means your machine blocked the small local server.

## What to watch for

The model answers the partner's yes or no question, so check what it may promise. A real
partner needs sign in and longer waits between checks. This lab has neither.

## Where to go next

Go to [Ask a person first](human-in-loop.md). It puts a person in front of risky actions.
