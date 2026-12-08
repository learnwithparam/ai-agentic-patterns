# Coordinate through neighbours

## 1. Hook & Goal

**The problem:** A warehouse picker needs the shortest walk from the door to a shelf. Walls block the way.

The first try asks the model to write the moves. The moves look sensible. They hit walls or take a
longer way round.

**Your goal:** Run both ways on the same job. Compare this count: shortest legal routes. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Route a picker with cellular rules.](../images/canvas/cellular-automata.svg)

> **Shows:** how the pattern works in one picture: route a picker with cellular rules.

<!-- /canvas -->

Each floor square follows one cellular rule. The model only reads the request.

1. The model names the shelf as structured output.
2. The shelf square starts at distance zero.
3. Each round, open squares take one more than their nearest neighbour.
4. The picker always steps to a neighbour that is one closer.

For example, a picker asks for mugs. The model answers with a shelf letter. Code spreads numbers out from
that shelf until the door has one.

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    participant Floor
    Code->>Model: which shelf holds this
    Model-->>Code: shelf letter
    Code->>Floor: spread distances round by round
    alt the door got a number
        Code->>Floor: walk downhill to the shelf
    else no open path
        Code->>Code: stop with an error
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [cellular rule](../glossary.md#c-cellular-rule) | A small rule each square follows. It looks only at its neighbours. | Each square follows a cellular rule. |
| [structured output](../glossary.md#c-structured-output) | A reply in a fixed shape that your code can read. The model fills in the fields. | The shelf letter arrives as structured output. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab cellular-automata naive
```

Expect: a Measure line that names shortest legal routes. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 0<!-- from: docs/runs/cellular-automata.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab cellular-automata
```

Expect: the same two closing lines. The saved total for the pattern is 3<!-- from: docs/runs/cellular-automata.json#pattern.value -->.

Add `--case 2` or `--case 3` for other floors.

**Fix if stuck:** An error about no open path means walls close off the shelf.

### Step 3: Read the numbers

There are three floors. A route counts only if it is legal and as short as possible. The most
possible is 3.

| Version | Shortest legal routes |
| --- | --- |
| Model writes the moves | 0<!-- from: docs/runs/cellular-automata.json#naive.value --> |
| Cellular rounds | 3<!-- from: docs/runs/cellular-automata.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/cellular-automata.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/cellular-automata.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `open_neighbours`. Make it treat walls as open squares. Then run the test:

```bash
uv run pytest tests/promises/test_cellular_automata.py
```

Expect: the test fails, because routes can now pass through walls.

**Fix if stuck:** If the test still passes, check that your edit is inside `open_neighbours` in `src/agentic_patterns/patterns/p45_cellular_automata.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p45_cellular_automata.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p45_cellular_automata.py`. The promise test is `tests/promises/test_cellular_automata.py`. The saved numbers are in `docs/runs/cellular-automata.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** This job has an exact method, so code should do it. The model is still useful for reading
what the picker wants. Cellular rules suit grids. They do not suit open ended judgement.

**Next:** Go to [Talk across agents with A2A](a2a-protocol.md). It talks to an [agent](../glossary.md#c-agent) that another company runs.
