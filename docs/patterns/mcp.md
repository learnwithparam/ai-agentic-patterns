# Connect tools over MCP

## 1. Hook & Goal

**The problem:** A small theatre wants to know how many seats it can still sell. The box office program has the
numbers.

The first try copies the list of tools into the app by hand. Later the box office adds a new
tool for seats held for groups. The app never hears of it, so it offers held seats for sale.

**Your goal:** Run both ways on the same job. Compare this count: correct seat counts. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Connect tools over MCP.](../images/canvas/mcp.svg)

> **Shows:** how the pattern works in one picture: connect tools over MCP.

<!-- /canvas -->

The box office runs as an MCP server. The app asks it which tools it has. This uses MCP.

1. The app starts the server and asks for its tools.
2. A guard step passes every listed tool to the model, with the server's own words.
3. The model asks for a tool, and the app calls it on the server.

For example, the held seats tool shows up with no change to the app.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [MCP](../glossary.md#c-mcp) | A shared way for an app to find and call tools on a server. | The shared way to talk to the server is MCP. |
| [MCP server](../glossary.md#c-mcp-server) | A program that offers tools over MCP. | The box office program is an MCP server. |
| [tool](../glossary.md#c-tool) | A job in your code that the model may ask you to run. | Each thing the model can ask for is a tool. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab mcp naive
```

Expect: a Measure line that names correct seat counts. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 0<!-- from: docs/runs/mcp.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab mcp
```

Expect: the same two closing lines. The saved total for the pattern is 3<!-- from: docs/runs/mcp.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** The server runs as its own process. An import error there shows up as a lost link. The app only sees what the server lists. Check the printed tool names.

### Step 3: Read the numbers

There are three questions. Code works out the true free seats, with sold and held seats taken
away. More is better. Both versions call the same server. Only the tool list differs.

| Version | Correct counts |
| --- | --- |
| Copied tool list | 0<!-- from: docs/runs/mcp.json#naive.value --> |
| Ask the server | 3<!-- from: docs/runs/mcp.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/mcp.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/mcp.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `as_model_tools`. Make it return an empty list. Then run the test:

```bash
uv run pytest tests/promises/test_mcp.py
```

Expect: the test fails, because the model is now offered no tools at all.

**Fix if stuck:** If the test still passes, check that your edit is inside `as_model_tools` in `src/agentic_patterns/patterns/p10_mcp.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p10_mcp.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p10_mcp.py`. The promise test is `tests/promises/test_mcp.py`. The saved numbers are in `docs/runs/mcp.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** You now trust the server's words, and the model reads them. Connect only to servers you trust. A
new tool can also change data, so check what each one does.

**Next:** Go to [Run model code safely](code-execution.md). Some jobs are best written as code.
