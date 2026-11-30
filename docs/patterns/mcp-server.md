# Build an MCP server

## The problem

A bike shop wants its staff to ask about service records. There are many rows for each bike.

The first try is a server with one tool that returns every row. The model must find the right
rows and add them up. It reads a lot of text, and now and then it gets a figure wrong.

## How it works

<!-- canvas -->
![Build an MCP server.](../images/canvas/mcp-server.svg)

Step through [Build an MCP server](https://canvas.learnwithparam.com/case.html#patterns-tools/5) one part at a time.
<!-- /canvas -->

The server answers the questions staff really ask. Code does the sums inside it.

1. A tool gives one bike's totals, counts and last visit.
2. A resource gives the price list, and a prompt tells the model how to answer.
3. A guard turns an unknown bike number into a clear error.

For example, a typo in a bike number gets an error that shows the right shape.

### The flow

```mermaid
sequenceDiagram
    participant App as Your app
    participant Server
    participant Model
    App->>Server: list tools and read the price list
    App->>Model: the question and the tools
    Model-->>App: ask for one bike
    App->>Server: bike history
    alt the bike exists
        Server-->>App: totals from code
    else it is unknown
        Server-->>App: a clear error
    end
    App->>Model: the result
```

### Concepts

- The program you build is an [MCP server](../glossary.md#c-mcp-server).
- It is reached over [MCP](../glossary.md#c-mcp).
- Each question it can answer is a [tool](../glossary.md#c-tool).
- The unknown bike check is a [guard](../glossary.md#c-guard).

## Run it

```bash
uv run lab mcp-server naive
uv run lab mcp-server
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are six questions. Each question runs three times. Code works out each true answer from the
same records, out of 18. More is better. The first version also reads much more text.

| Version | Correct answers |
| --- | --- |
| Dump every row | 13<!-- from: docs/runs/mcp-server.json#naive.value --> |
| Focused tools | 18<!-- from: docs/runs/mcp-server.json#pattern.value --> |

Now break it. Open the pattern file and find `rows_for`. Make it return an empty list for an unknown bike. Then run the test:

```bash
uv run pytest tests/promises/test_mcp_server.py
```

The test fails, because the error no longer tells the model what a bike number looks like.

## Stuck points

- This server library hides the words of a plain error. Raise its tool error type instead.
- Do not print inside the server. The app reads the same stream.

## What to watch for

Build tools around questions, not around tables. Every new kind of question may need a new field.
Keep writes in separate tools, so you can check them.

## Where to go next

Go to [Search a large tool set](tool-search.md). It helps when tools pile up.
