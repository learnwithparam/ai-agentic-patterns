# Separate events from facts

## 1. Hook & Goal

**The problem:** A pet clinic keeps notes on a dog. Some notes say what is true now, like the food. Others say
what happened, like a sick visit.

The first try fetches notes that share words with the question. It may fetch old food, or miss
some visits. Then the count and the answer are wrong.

**Your goal:** Run both ways on the same job. Compare this count: correct answers about the pet. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Separate events from facts.](../images/canvas/episodic-semantic-memory.svg)

> **Shows:** how the pattern works in one picture: separate events from facts.

<!-- /canvas -->

The notes are sorted into two kinds. A fact is true until it changes. An event happened once.

1. The model sorts a few notes at a time.
2. For facts, code keeps the newest one. A guard stops an old note from winning.
3. For events, code keeps each date and counts them.

For example, the food changes during the year, and only the latest food stays. Both versions have
the same size limit.

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    Code->>Model: sort these notes
    Model-->>Code: facts and events
    alt the fact is newer
        Code->>Code: replace the old fact
    else it is older
        Code->>Code: keep the newer fact
    end
    Code->>Code: count the events
    Code->>Model: memory and the question
    Model-->>Code: answer
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [fact](../glossary.md#c-fact) | Something that stays true until it changes. | A fact is replaced when it changes. |
| [event](../glossary.md#c-event) | Something that happened once, on one day. | An event is added to a list and counted. |
| [memory](../glossary.md#c-memory) | Notes your code keeps and sends again later. | Both are kept as memory. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab episodic-semantic-memory naive
```

Expect: a Measure line that names correct answers about the pet. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 4<!-- from: docs/runs/episodic-semantic-memory.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab episodic-semantic-memory
```

Expect: the same two closing lines. The saved total for the pattern is 6<!-- from: docs/runs/episodic-semantic-memory.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** A missing answer may mean the note was not sorted into either kind. New kinds of fact or event need to be added to the lists in the code.

### Step 3: Read the numbers

There are six questions about the dog. Code looks for the true answer in each reply. More is
better.

| Version | Correct answers |
| --- | --- |
| One pile of notes | 4<!-- from: docs/runs/episodic-semantic-memory.json#naive.value --> |
| Facts and events | 6<!-- from: docs/runs/episodic-semantic-memory.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/episodic-semantic-memory.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/episodic-semantic-memory.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `update_fact`. Make it always take the latest note it reads. Then run the test:

```bash
uv run pytest tests/promises/test_episodic_semantic_memory.py
```

Expect: the test fails, because an old note read late now replaces the new food.

**Fix if stuck:** If the test still passes, check that your edit is inside `update_fact` in `src/agentic_patterns/patterns/p37_episodic_semantic_memory.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p37_episodic_semantic_memory.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p37_episodic_semantic_memory.py`. The promise test is `tests/promises/test_episodic_semantic_memory.py`. The saved numbers are in `docs/runs/episodic-semantic-memory.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** Sorting costs calls before anyone asks a question. It pays off when the notes are read many
times. Keep the first notes too, so you can sort them again.

**Next:** Go to [Link facts in a graph](graph-memory.md). Some answers need a chain of facts.
