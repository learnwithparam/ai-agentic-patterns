# Answer from documents

## The problem

Staff ask questions about the holiday policy. The policy is longer than the amount of text we
choose to send.

The first try pastes the policy and cuts it at the size limit. The rules near the end are never
sent. The model cannot answer from text it did not get.

## How it works

<!-- canvas -->
![Answer from documents.](../images/canvas/knowledge-retrieval.svg)

Step through [Answer from documents](https://canvas.learnwithparam.com/case.html#patterns-memory/3) one part at a time.
<!-- /canvas -->

Plain code picks the sections that share rare words with the question. This is retrieval. Both
versions send the same amount of text.

1. Score each section against the question.
2. Send the best ones, up to the budget.
3. Ask for the answer and the section name. A guard checks the name was sent.

For example, a question about moving house finds the moving house section. The answer is then a
grounded answer.

### The flow

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    Code->>Code: find the best sections
    Code->>Model: sections and the question
    Model-->>Code: answer and section name
    alt the named section was sent
        Code->>Code: show the answer
    else the name is made up
        Code->>Code: say it cannot find it
    end
```

### Concepts

- Picking sections is [retrieval](../glossary.md#c-retrieval).
- The size limit is a [budget](../glossary.md#c-budget).
- An answer with a real section name is a [grounded answer](../glossary.md#c-grounded-answer).

## Run it

```bash
uv run lab knowledge-retrieval naive
uv run lab knowledge-retrieval
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are six questions with known answers. Code looks for the right figure in each reply. More
is better.

| Version | Correct answers |
| --- | --- |
| Cut the policy | 1<!-- from: docs/runs/knowledge-retrieval.json#naive.value --> |
| Retrieve sections | 6<!-- from: docs/runs/knowledge-retrieval.json#pattern.value --> |

Now break it. Open the pattern file and find `grounded`. Make it always return `True`. Then run the test:

```bash
uv run pytest tests/promises/test_knowledge_retrieval.py
```

The test fails, because an answer from a made up section is now shown.

## Stuck points

- Word matching misses a question that uses other words. Add the words staff really use.
- If the right section is not in the printed list, the search is the problem.

## What to watch for

The guard checks the section name, not the figure. A person should still open the section for a
big decision. A short document needs no search at all, so send it whole.

## Where to go next

Go to [Search until the answer is found](agentic-rag.md). One search is not always enough.
