# Rewrite vague questions

## The problem

A reader chats with a library. They name a book, change their mind, and then say "did she write
one too?"

The first try searches with all the words they typed. The old book and the unwanted topic are
still in there. The search then lists the wrong book first.

## How it works

<!-- canvas -->
![Rewrite vague questions.](../images/canvas/query-rewriter.svg)

Step through [Rewrite vague questions](https://canvas.learnwithparam.com/case.html#patterns-memory/5) one part at a time.
<!-- /canvas -->

The model turns the chat into a few clear search words. This is a query rewrite.

1. Send the chat and ask for the words the reader wants now.
2. A guard checks the words are not empty.
3. Search the list of books with them.

For example, "her" becomes the name of the writer, and the rejected topic is dropped.

### The flow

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

### Concepts

- Making new search words is a [query rewrite](../glossary.md#c-query-rewrite).
- The check for empty words is a [guard](../glossary.md#c-guard).

## Run it

```bash
uv run lab query-rewriter naive
uv run lab query-rewriter
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are three chats. For each one, the true wanted book is known. Code checks whether it comes
first. More is better.

| Version | Right book first |
| --- | --- |
| Search the chat | 0<!-- from: docs/runs/query-rewriter.json#naive.value --> |
| Rewrite, then search | 3<!-- from: docs/runs/query-rewriter.json#pattern.value --> |

Now break it. Open the pattern file and find `usable`. Make it return the new words without a check. Then run the test:

```bash
uv run pytest tests/promises/test_query_rewriter.py
```

The test fails, because the search now runs with no useful words.

## Stuck points

- Print the search words. A wrong book often means a wrong word was kept.
- This search only matches words. A smarter search may need less rewriting.

## What to watch for

The rewrite adds one call to each search. It can also drop a word the reader still wants. Show
people what you searched for, so they can fix it.

## Where to go next

Go to [Check retrieved text](relevancy-check.md). Found text is not always the right text.
