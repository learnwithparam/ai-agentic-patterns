# Link facts in a graph

## 1. Hook & Goal

**The problem:** A charity must know who can approve a spend. The notes say who holds each fund and who reports
to whom. Some people have limits, and some are away.

The first try pastes every note and the rules, then asks. The model follows the links again for
each question. It can stop at the wrong person, though most of its answers are right.

**Your goal:** Run both ways on the same job. Compare this count: right approvers. Then break the guard and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Link facts in a graph.](../images/canvas/graph-memory.svg)

> **Shows:** how the pattern works in one picture: link facts in a graph.

<!-- /canvas -->

The model reads the notes once and lists the links. Your code stores them as a graph. Then code
follows the links.

1. The model lists links, such as who reports to whom. This is structured output.
2. A guard drops any link with a name the notes never say.
3. Code walks from the project to the right approver.

For example, a large spend moves up from one person to the next until a limit fits.

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    Code->>Model: list the links in these notes
    Model-->>Code: links
    alt the names are in the notes
        Code->>Code: store the link
    else a name is new
        Code->>Code: drop the link
    end
    Code->>Code: follow the links to the approver
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [graph](../glossary.md#c-graph) | Names joined by links, such as who reports to whom. | The stored links form a graph. |
| [guard](../glossary.md#c-guard) | A check in code that stops a bad step. | The check on names is a guard. |
| [structured output](../glossary.md#c-structured-output) | A reply in a fixed shape that your code can read. The model fills in the fields. | The links come back as structured output. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab graph-memory naive
```

Expect: a Measure line that names right approvers. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 18<!-- from: docs/runs/graph-memory.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab graph-memory
```

Expect: the same two closing lines. The saved total for the pattern is 18<!-- from: docs/runs/graph-memory.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** An `unknown` answer means a link is missing. The model did not list it. The guard checks names, not whether a link is true. Read the links for key jobs.

### Step 3: Read the numbers

There are six spends with a known approver. Each one runs three times. Code compares each name,
out of 18. More is better.

In this run the pattern did not win. Pasting all the notes named every approver too.

| Version | Right approvers |
| --- | --- |
| Paste all notes | 18<!-- from: docs/runs/graph-memory.json#naive.value --> |
| Graph and code | 18<!-- from: docs/runs/graph-memory.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/graph-memory.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/graph-memory.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `keep_links`. Make it keep every link. Then run the test:

```bash
uv run pytest tests/promises/test_graph_memory.py
```

Expect: the test fails, because a name from nowhere is now stored.

**Fix if stuck:** If the test still passes, check that your edit is inside `keep_links` in `src/agentic_patterns/patterns/p41_graph_memory.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p41_graph_memory.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p41_graph_memory.py`. The promise test is `tests/promises/test_graph_memory.py`. The saved numbers are in `docs/runs/graph-memory.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** Building the graph costs one large call. In our run it used fewer calls but a few more tokens.
Try pasting the notes first. A graph may pay off with many more questions about the same notes.
Build it again when the notes change.

**Next:** Go to [Connect tools over MCP](mcp.md). It lets an app find [tools](../glossary.md#c-tool) on a server.
