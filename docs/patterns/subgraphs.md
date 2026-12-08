# Nest one workflow inside another

## 1. Hook & Goal

**The problem:** A credit union checks joint loans. Each person sends a list of pay and debts. Some are paid
weekly, some every two weeks or every quarter.

The first try is one prompt that reads everything and decides. The answer looks tidy. The monthly
figures are often wrong, and the decision rests on them.

**Your goal:** Run both ways on the same job. Compare this count: correct loan figures and decisions. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Nest an applicant subgraph in a loan check.](../images/canvas/subgraphs.svg)

> **Shows:** how the pattern works in one picture: nest an applicant subgraph in a loan check.

<!-- /canvas -->

Each person goes through the same small [workflow](../glossary.md#c-workflow), called a subgraph.

1. The model lists each amount and how often it is paid.
2. Code turns every amount into a monthly figure.
3. Only the name and two totals go back to the parent.
4. The parent applies the lending rule in code.

For example, one person is paid every week. The model only writes the amount and the word week. Code does
the sum.

```mermaid
sequenceDiagram
    participant Parent
    participant Sub as Applicant subgraph
    participant Model
    Parent->>Sub: one person and their papers
    Sub->>Model: list amounts as written
    Model-->>Sub: amounts and how often
    Sub->>Sub: convert to monthly totals
    Sub-->>Parent: name and totals only
    alt debts are above the limit
        Parent->>Parent: refuse the loan
    else debts are within the limit
        Parent->>Parent: approve the loan
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [subgraph](../glossary.md#c-subgraph) | A small workflow used as one step of a bigger one. | The work for one person is a subgraph. |
| [state](../glossary.md#c-state) | The data a workflow holds while it runs. | The subgraph keeps its own state. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab subgraphs naive
```

Expect: a Measure line that names correct loan figures and decisions. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 1<!-- from: docs/runs/subgraphs.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab subgraphs
```

Expect: the same two closing lines. The saved total for the pattern is 7<!-- from: docs/runs/subgraphs.json#pattern.value -->.

Add `--case 2` for the second loan file.

**Fix if stuck:** A key error means the model used a word for how often. The code does not know it.

### Step 3: Read the numbers

There are two loan files with two people each. Code checks each monthly figure and each final
decision. The most possible is 10.

| Version | Correct figures and decisions |
| --- | --- |
| One flat prompt | 1<!-- from: docs/runs/subgraphs.json#naive.value --> |
| One subgraph per person | 7<!-- from: docs/runs/subgraphs.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/subgraphs.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/subgraphs.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `outputs_only`. Make it return the whole state. Then run the test:

```bash
uv run pytest tests/promises/test_subgraphs.py
```

Expect: the test fails, because private working data now leaks into the parent.

**Fix if stuck:** If the test still passes, check that your edit is inside `outputs_only` in `src/agentic_patterns/patterns/p25_subgraphs.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p25_subgraphs.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p25_subgraphs.py`. The promise test is `tests/promises/test_subgraphs.py`. The saved numbers are in `docs/runs/subgraphs.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The model can still miss a line or read it wrong. A person should check refused loans. Use a
subgraph when the same steps repeat, or when their data should stay inside.

**Next:** Go to [Share a blackboard](blackboard.md). It lets [agents](../glossary.md#c-agent) share what they find.
