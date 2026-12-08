# Answer from documents

## 1. Hook & Goal

**The problem:** Staff ask questions about the holiday [policy](../glossary.md#c-policy). The policy is longer than the amount of text we
choose to send.

The first try pastes the policy and cuts it at the size limit. The rules near the end are never
sent. The model cannot answer from text it did not get.

**Your goal:** Run both ways on the same job. Compare this count: correct answers from the policy. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Answer from the right policy sections.](../images/canvas/knowledge-retrieval.svg)

> **Shows:** how the pattern works in one picture: answer from the right policy sections.

<!-- /canvas -->

Plain code picks the sections that share rare words with the question. This is retrieval. Both
versions send the same amount of text.

1. Score each section against the question.
2. Send the best ones, up to the budget.
3. Ask for the answer and the section name. A guard checks the name was sent.

For example, a question about moving house finds the moving house section. The answer is then a
grounded answer.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [retrieval](../glossary.md#c-retrieval) | Picking the parts of a store that fit a question. | Picking sections is retrieval. |
| [budget](../glossary.md#c-budget) | A fixed limit on calls or on text. | The size limit is a budget. |
| [grounded answer](../glossary.md#c-grounded-answer) | An answer that points to text the model was given. | An answer with a real section name is a grounded answer. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab knowledge-retrieval naive
```

Expect: a Measure line that names correct answers from the policy. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 1<!-- from: docs/runs/knowledge-retrieval.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab knowledge-retrieval
```

Expect: the same two closing lines. The saved total for the pattern is 6<!-- from: docs/runs/knowledge-retrieval.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** Word matching misses a question that uses other words. Add the words staff really use. If the right section is not in the printed list, the search is the problem.

### Step 3: Read the numbers

There are six questions with known answers. Code looks for the right figure in each reply. More
is better.

| Version | Correct answers |
| --- | --- |
| Cut the policy | 1<!-- from: docs/runs/knowledge-retrieval.json#naive.value --> |
| Retrieve sections | 6<!-- from: docs/runs/knowledge-retrieval.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/knowledge-retrieval.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/knowledge-retrieval.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `grounded`. Make it always return `True`. Then run the test:

```bash
uv run pytest tests/promises/test_knowledge_retrieval.py
```

Expect: the test fails, because an answer from a made up section is now shown.

**Fix if stuck:** If the test still passes, check that your edit is inside `grounded` in `src/agentic_patterns/patterns/p14_knowledge_retrieval.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p14_knowledge_retrieval.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p14_knowledge_retrieval.py`. The promise test is `tests/promises/test_knowledge_retrieval.py`. The saved numbers are in `docs/runs/knowledge-retrieval.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The guard checks the section name, not the figure. A person should still open the section for a
big decision. A short document needs no search at all, so send it whole.

**Next:** Go to [Search until the answer is found](agentic-rag.md). One search is not always enough.
