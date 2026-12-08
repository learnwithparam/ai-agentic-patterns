# Search until the answer is found

## 1. Hook & Goal

**The problem:** A shop gets questions about warranty cover. The product sheet points to a cover [plan](../glossary.md#c-plan). The plan
points to another note, which holds the real number of years.

The first try searches once with the question. It gets the sheet, but not the last note. The
answer is then a guess or the wrong figure.

**Your goal:** Run both ways on the same job. Compare this count: correct warranty answers. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Search until the answer is found.](../images/canvas/agentic-rag.svg)

> **Shows:** how the pattern works in one picture: search until the answer is found.

<!-- /canvas -->

The model gets a search tool. It reads each result and decides what to search next. This is an
agent loop.

1. The model asks to search.
2. Your code runs the search and sends back the text.
3. A guard refuses repeat searches and stops at a budget.

For example, the first search finds the plan name. The second search uses that name.

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    Code->>Model: the question and a search tool
    Model-->>Code: search for the product
    Code-->>Model: product sheet
    Model-->>Code: search for the plan
    alt the search is new and within the limit
        Code-->>Model: the matching files
    else it repeats or the limit is used up
        Code-->>Model: no more searches
    end
    Model-->>Code: years of cover
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [tool](../glossary.md#c-tool) | A job in your code that the model may ask you to run. | The search is a tool. |
| [agent loop](../glossary.md#c-agent-loop) | The model asks for tools, again and again, until it can answer. | Asking, reading and asking again is an agent loop. |
| [budget](../glossary.md#c-budget) | A fixed limit on calls or on text. | The limit on searches is a budget. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab agentic-rag naive
```

Expect: a Measure line that names correct warranty answers. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 0<!-- from: docs/runs/agentic-rag.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab agentic-rag
```

Expect: the same two closing lines. The saved total for the pattern is 3<!-- from: docs/runs/agentic-rag.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** The model may stop too early. Read the printed searches to see where it stopped. An answer that starts with another number is counted as wrong. Ask for the years first.

### Step 3: Read the numbers

There are three questions. Code reads the first number in each answer. It compares it with the
true number of years. More is better.

| Version | Correct answers |
| --- | --- |
| One search | 0<!-- from: docs/runs/agentic-rag.json#naive.value --> |
| Search in a loop | 3<!-- from: docs/runs/agentic-rag.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/agentic-rag.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/agentic-rag.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `may_search`. Make it always return `True`. Then run the test:

```bash
uv run pytest tests/promises/test_agentic_rag.py
```

Expect: the test fails, because a repeated search now runs again.

**Fix if stuck:** If the test still passes, check that your edit is inside `may_search` in `src/agentic_patterns/patterns/p23_agentic_rag.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p23_agentic_rag.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p23_agentic_rag.py`. The promise test is `tests/promises/test_agentic_rag.py`. The saved numbers are in `docs/runs/agentic-rag.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** Each search costs one more call. Use a loop only when one search is not enough. Always set a
limit, or a confused model can search for ever.

**Next:** Go to [Rewrite vague questions](query-rewriter.md). It fixes the search words.
