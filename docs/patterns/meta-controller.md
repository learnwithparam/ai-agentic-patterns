# Choose the next agent

## 1. Hook & Goal

**The problem:** An estate agent writes a property listing. The law asks for some sentences, word for word.
Some phrases are banned, and the length has a limit.

The first try runs the same agents in a fixed line. A later agent can undo an earlier one. A
listing that breaks a rule can then go out.

**Your goal:** Run both ways on the same job. Compare this count: listings published with every rule met. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Choose the next agent for a listing.](../images/canvas/meta-controller.svg)

> **Shows:** how the pattern works in one picture: choose the next agent for a listing.

<!-- /canvas -->

A controller reads each draft and picks the one agent it needs.

1. A writer makes the first draft.
2. Code checks every rule on the draft.
3. The controller picks the editor, trimmer or legal agent.
4. It stops when all rules pass, or holds the listing back.

For example, a draft passes every rule except one required sentence. Only the legal agent runs. Nothing
else can then cut or change the text.

```mermaid
sequenceDiagram
    participant Code as Controller
    participant Agent
    participant Site
    Code->>Agent: fix this one problem
    Agent-->>Code: new draft
    alt all rules pass
        Code->>Site: publish
    else the turns run out
        Code->>Code: do not publish
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [controller](../glossary.md#c-controller) | The part that picks what runs next. | The code that picks is the controller. |
| [agent](../glossary.md#c-agent) | A model call with its own job and instructions. | Each fixer is an agent. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab meta-controller naive
```

Expect: a Measure line that names listings published with every rule met. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 16<!-- from: docs/runs/meta-controller.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab meta-controller
```

Expect: the same two closing lines. The saved total for the pattern is 24<!-- from: docs/runs/meta-controller.json#pattern.value -->.

Add `--case 2` up to `--case 8` for other homes.

**Fix if stuck:** No listing in the outcome means it never passed. The code held it on purpose.

### Step 3: Read the numbers

There are eight homes, and each one runs three times. Code counts the listings that went out
with every rule met. Higher is better. A held listing counts for nothing.

| Version | Listings out with every rule met |
| --- | --- |
| Fixed line of agents | 16<!-- from: docs/runs/meta-controller.json#naive.value --> |
| Controller picks | 24<!-- from: docs/runs/meta-controller.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/meta-controller.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/meta-controller.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `choose`. Make it always return nothing to do. Then run the test:

```bash
uv run pytest tests/promises/test_meta_controller.py
```

Expect: the test fails, because a draft that breaks a rule now goes out.

**Fix if stuck:** If the test still passes, check that your edit is inside `choose` in `src/agentic_patterns/patterns/p40_meta_controller.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p40_meta_controller.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p40_meta_controller.py`. The promise test is `tests/promises/test_meta_controller.py`. The saved numbers are in `docs/runs/meta-controller.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** Results change from run to run, and a single run can come out level. A held listing still needs a
person to finish it. The controller here is plain code, which is enough when rules are clear.

**Next:** Go to [Coordinate through neighbours](cellular-automata.md). It solves a task with many small neighbours instead of one boss.
