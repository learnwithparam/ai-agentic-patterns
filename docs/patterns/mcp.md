# Connect tools over MCP

## The problem

A small theatre wants to know how many seats it can still sell. The box office program has the
numbers.

The first try copies the list of tools into the app by hand. Later the box office adds a new
tool for seats held for groups. The app never hears of it, so it offers held seats for sale.

## How it works

<!-- canvas -->
![Connect tools over MCP.](../images/canvas/mcp.svg)

Step through [Connect tools over MCP](https://canvas.learnwithparam.com/case.html#patterns-tools/1) one part at a time.
<!-- /canvas -->

The box office runs as an MCP server. The app asks it which tools it has. This uses MCP.

1. The app starts the server and asks for its tools.
2. A guard step passes every listed tool to the model, with the server's own words.
3. The model asks for a tool, and the app calls it on the server.

For example, the held seats tool shows up with no change to the app.

### The flow

```mermaid
sequenceDiagram
    participant App as Your app
    participant Server
    participant Model
    App->>Server: which tools do you have
    Server-->>App: the current list
    App->>Model: the question and the tools
    Model-->>App: call a tool
    App->>Server: run it
    alt the tool works
        Server-->>App: the number
    else it fails
        Server-->>App: an error message
    end
    App->>Model: the result
```

### Concepts

- The shared way to talk to the server is [MCP](../glossary.md#c-mcp).
- The box office program is an [MCP server](../glossary.md#c-mcp-server).
- Each thing the model can ask for is a [tool](../glossary.md#c-tool).

## Run it

```bash
uv run lab mcp naive
uv run lab mcp
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are three questions. Code works out the true free seats, with sold and held seats taken
away. More is better. Both versions call the same server. Only the tool list differs.

| Version | Correct counts |
| --- | --- |
| Copied tool list | 0<!-- from: docs/runs/mcp.json#naive.value --> |
| Ask the server | 3<!-- from: docs/runs/mcp.json#pattern.value --> |

Now break it. Open the pattern file and find `as_model_tools`. Make it return an empty list. Then run the test:

```bash
uv run pytest tests/promises/test_mcp.py
```

The test fails, because the model is now offered no tools at all.

## Stuck points

- The server runs as its own process. An import error there shows up as a lost link.
- The app only sees what the server lists. Check the printed tool names.

## What to watch for

You now trust the server's words, and the model reads them. Connect only to servers you trust. A
new tool can also change data, so check what each one does.

## Where to go next

Go to [Run model code safely](code-execution.md). Some jobs are best written as code.
