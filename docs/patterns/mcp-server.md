# Build an MCP server

## 1. Hook & Goal

**The problem:** A bike shop wants its staff to ask about service records. There are many rows for each bike.

The first try is a server with one tool that returns every row. The model must find the right
rows and add them up. It reads a lot of text, and now and then it gets a figure wrong.

**Your goal:** Run both ways on the same job. Compare this count: correct answers from the records. Then break the guard and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Build an MCP server.](../images/canvas/mcp-server.svg)

> **Shows:** how the pattern works in one picture: build an MCP server.

<!-- /canvas -->

The server answers the questions staff really ask. Code does the sums inside it.

1. A tool gives one bike's totals, counts and last visit.
2. A resource gives the price list, and a prompt tells the model how to answer.
3. A guard turns an unknown bike number into a clear error.

For example, a typo in a bike number gets an error that shows the right shape.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [MCP server](../glossary.md#c-mcp-server) | A program that offers tools over MCP. | The program you build is an MCP server. |
| [MCP](../glossary.md#c-mcp) | A shared way for an app to find and call tools on a server. | It is reached over MCP. |
| [tool](../glossary.md#c-tool) | A job in your code that the model may ask you to run. | Each question it can answer is a tool. |
| [guard](../glossary.md#c-guard) | A check in code that stops a bad step. | The unknown bike check is a guard. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab mcp-server naive
```

Expect: a Measure line that names correct answers from the records. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 13<!-- from: docs/runs/mcp-server.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab mcp-server
```

Expect: the same two closing lines. The saved total for the pattern is 18<!-- from: docs/runs/mcp-server.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** This server library hides the words of a plain error. Raise its tool error type instead. Do not print inside the server. The app reads the same stream.

### Step 3: Read the numbers

There are six questions. Each question runs three times. Code works out each true answer from the
same records, out of 18. More is better. The first version also reads much more text.

| Version | Correct answers |
| --- | --- |
| Dump every row | 13<!-- from: docs/runs/mcp-server.json#naive.value --> |
| Focused tools | 18<!-- from: docs/runs/mcp-server.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/mcp-server.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/mcp-server.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `rows_for`. Make it return an empty list for an unknown bike. Then run the test:

```bash
uv run pytest tests/promises/test_mcp_server.py
```

Expect: the test fails, because the error no longer tells the model what a bike number looks like.

**Fix if stuck:** If the test still passes, check that your edit is inside `rows_for` in `src/agentic_patterns/patterns/p49_mcp_server.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p49_mcp_server.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p49_mcp_server.py`. The promise test is `tests/promises/test_mcp_server.py`. The saved numbers are in `docs/runs/mcp-server.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** Build tools around questions, not around tables. Every new kind of question may need a new field.
Keep writes in separate tools, so you can check them.

**Next:** Go to [Search a large tool set](tool-search.md). It helps when tools pile up.
