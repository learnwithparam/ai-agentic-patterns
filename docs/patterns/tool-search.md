# Search a large tool set

## 1. Hook & Goal

**The problem:** A city help line has one [tool](../glossary.md#c-tool) for each of its many services. A caller needs only one.

The first try sends every tool with every request. The model reads the whole list each time. That
costs many tokens.

**Your goal:** Run both ways on the same job. Compare this count: tokens used (a wrong action adds 10000). Then break the guard and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Search a large tool set.](../images/canvas/tool-search.svg)

> **Shows:** how the pattern works in one picture: search a large tool set.

<!-- /canvas -->

The model gets one tool at first, a tool search. It finds tools by their words. Only those are
loaded.

1. The model searches with a few words.
2. Plain code finds the best tools and adds them.
3. A guard runs a tool only if it was loaded.

For example, a dark street light search loads a few tools about lights and streets.

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    Code->>Model: the call and a search tool
    Model-->>Code: search words
    Code->>Code: find matching tools
    Code->>Model: the call and these tools
    Model-->>Code: pick a tool
    alt the tool was loaded
        Code->>Code: run it
    else it was not
        Code->>Model: search first
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [tool search](../glossary.md#c-tool-search) | A tool that finds other tools by their words. | Finding tools by words is tool search. |
| [tokens](../glossary.md#c-token) | A small piece of text that the model reads or writes. | Cost is counted in tokens. |
| [guard](../glossary.md#c-guard) | A check in code that stops a bad step. | Refusing tools that were not loaded is a guard. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab tool-search naive
```

Expect: a Measure line that names tokens used (a wrong action adds 10000). A line with the calls, tokens and cost follows. The saved total for this version is 15307<!-- from: docs/runs/tool-search.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab tool-search
```

Expect: the same two closing lines. The saved total for the pattern is 4910<!-- from: docs/runs/tool-search.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** If a search finds nothing useful, add the words callers use to the tool text. The search adds one more call. A short tool list does not need it.

### Step 3: Read the numbers

There are three calls. Code adds up the tokens used. A wrong action adds a penalty of 10000. Lower
is better. In the saved run no penalty was added, so the gap is tokens alone.

| Version | Tokens plus penalties |
| --- | --- |
| Send every tool | 15307<!-- from: docs/runs/tool-search.json#naive.value --> |
| Search, then load | 4910<!-- from: docs/runs/tool-search.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/tool-search.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/tool-search.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `may_call`. Make it always return `True`. Then run the test:

```bash
uv run pytest tests/promises/test_tool_search.py
```

Expect: the test fails, because a guessed tool now runs without being loaded.

**Fix if stuck:** If the test still passes, check that your edit is inside `may_call` in `src/agentic_patterns/patterns/p50_tool_search.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p50_tool_search.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p50_tool_search.py`. The promise test is `tests/promises/test_tool_search.py`. The saved numbers are in `docs/runs/tool-search.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The search is now a point of failure. A tool that is never found is never used. Log the searches
that find nothing.

**Next:** Go to [Write code that calls tools](code-mode.md). It cuts the number of calls.
