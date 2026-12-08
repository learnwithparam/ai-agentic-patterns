# Search many reasoning paths

## 1. Hook & Goal

**The problem:** A couple seats wedding guests at tables of four. Some pairs must sit apart, and some
must sit together.

The first try asks for the whole seating [plan](../glossary.md#c-plan) at once. One bad early table cannot be undone. The
plan breaks rules.

**Your goal:** Run both ways on the same job. Compare this count: broken seating rules. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Search several seating plans table by table.](../images/canvas/tree-of-thoughts.svg)

> **Shows:** how the pattern works in one picture: search several seating plans table by table.

<!-- /canvas -->

Grow a tree of choices. Each branch is one way to fill the next table.

1. The model offers several choices for the next table.
2. Code counts the broken rules in each partial plan. This count is the gate.
3. Code keeps the best few and drops the rest. This is pruning.
4. At the end, code picks the full plan with the fewest broken rules.
5. If no choice is usable, code asks again. Then it stops and leaves guests unseated.

For example, a choice seats two foes together. It scores worse and is dropped.

```mermaid
sequenceDiagram
    participant App as Your code
    participant Model
    loop each table
        App->>Model: offer several tables
        Model-->>App: choices
        App->>App: count broken rules
        alt the choice scores well
            App->>App: keep it
        else it scores badly
            App->>App: drop it
        end
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [Pruning](../glossary.md#c-pruning) | Dropping weak choices so you can work on the good ones. | Pruning means dropping weak choices early. |
| [gate](../glossary.md#c-gate) | A check in code that work must pass. The model cannot talk its way past it. | The rule count acts like a gate. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab tree-of-thoughts naive
```

Expect: a Measure line that names broken seating rules. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 21<!-- from: docs/runs/tree-of-thoughts.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab tree-of-thoughts
```

Expect: the same two closing lines. The saved total for the pattern is 3<!-- from: docs/runs/tree-of-thoughts.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** A plan that still breaks rules means the search kept too few choices.

### Step 3: Read the numbers

There are three weddings. Code counts broken rules, missing guests and double seats.

| Version | Broken rules |
| --- | --- |
| Whole plan at once | 21<!-- from: docs/runs/tree-of-thoughts.json#naive.value --> |
| Search table by table | 3<!-- from: docs/runs/tree-of-thoughts.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/tree-of-thoughts.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/tree-of-thoughts.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `score`. Make it return `0`. Then
run the test:

```bash
uv run pytest tests/promises/test_tree_of_thoughts.py
```

Expect: the test fails, because bad plans look as good as the best ones.

**Fix if stuck:** If the test still passes, check that your edit is inside `score` in `src/agentic_patterns/patterns/p38_tree_of_thoughts.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p38_tree_of_thoughts.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p38_tree_of_thoughts.py`. The promise test is `tests/promises/test_tree_of_thoughts.py`. The saved numbers are in `docs/runs/tree-of-thoughts.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** Search costs many more calls than one request. It does not promise a perfect plan.

For strict rules like these, a normal search in code can do better and costs nothing.

**Next:** Go to [Simulate before acting](mental-loop.md). It tries a move in a pretend world first.
