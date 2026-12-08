# Rewrite vague questions

## 1. Hook & Goal

**The problem:** A reader chats with a library. They name a book, change their mind, and then say "did she write
one too?"

The first try searches with all the words they typed. The old book and the unwanted topic are
still in there. The search then lists the wrong book first.

**Your goal:** Run both ways on the same job. Compare this count: right book listed first. Then break the guard and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Rewrite a chat into clear search words.](../images/canvas/query-rewriter.svg)

> **Shows:** how the pattern works in one picture: rewrite a chat into clear search words.

<!-- /canvas -->

The model turns the chat into a few clear search words. This is a query rewrite.

1. Send the chat and ask for the words the reader wants now.
2. A guard checks the words are not empty.
3. Search the list of books with them.

For example, "her" becomes the name of the writer, and the rejected topic is dropped.

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    Code->>Model: the whole chat
    Model-->>Code: search words
    alt the words are useful
        Code->>Code: search with them
    else they are empty
        Code->>Code: search with the reader's own words
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [query rewrite](../glossary.md#c-query-rewrite) | Turning a chat into a short, clear search. | Making new search words is a query rewrite. |
| [guard](../glossary.md#c-guard) | A check in code that stops a bad step. | The check for empty words is a guard. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab query-rewriter naive
```

Expect: a Measure line that names right book listed first. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 0<!-- from: docs/runs/query-rewriter.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab query-rewriter
```

Expect: the same two closing lines. The saved total for the pattern is 3<!-- from: docs/runs/query-rewriter.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** Print the search words. A wrong book often means a wrong word was kept. This search only matches words. A smarter search may need less rewriting.

### Step 3: Read the numbers

There are three chats. For each one, the true wanted book is known. Code checks whether it comes
first. More is better.

| Version | Right book first |
| --- | --- |
| Search the chat | 0<!-- from: docs/runs/query-rewriter.json#naive.value --> |
| Rewrite, then search | 3<!-- from: docs/runs/query-rewriter.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/query-rewriter.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/query-rewriter.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `usable`. Make it return the new words without a check. Then run the test:

```bash
uv run pytest tests/promises/test_query_rewriter.py
```

Expect: the test fails, because the search now runs with no useful words.

**Fix if stuck:** If the test still passes, check that your edit is inside `usable` in `src/agentic_patterns/patterns/p29_query_rewriter.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p29_query_rewriter.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p29_query_rewriter.py`. The promise test is `tests/promises/test_query_rewriter.py`. The saved numbers are in `docs/runs/query-rewriter.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The rewrite adds one call to each search. It can also drop a word the reader still wants. Show
people what you searched for, so they can fix it.

**Next:** Go to [Check retrieved text](relevancy-check.md). Found text is not always the right text.
