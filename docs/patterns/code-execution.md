# Run model code safely

## 1. Hook & Goal

**The problem:** Four people share a house. Some bills are split by days at home, and some by name. Leftover
cents follow a rule.

The first try asks the model to work out the shares itself. It shows its working and sounds
sure. Several figures still come out wrong.

**Your goal:** Run both ways on the same job. Compare this count: shares right to the cent. Then break the guard and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Run model code safely.](../images/canvas/code-execution.svg)

> **Shows:** how the pattern works in one picture: run model code safely.

<!-- /canvas -->

The model writes a short program. Your code runs it in a sandbox and checks the result.

1. The model writes the program.
2. The sandbox runs it with strict limits.
3. A guard checks the names and that the shares add up to the bills.

For example, a program that loses one cent is sent back to be fixed.

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    participant Runner as Sandbox
    Code->>Model: write a program for these bills
    Model-->>Code: program
    Code->>Runner: run it
    Runner-->>Code: shares
    alt the shares add up
        Code->>Code: use them
    else they do not
        Code->>Model: say what failed
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [sandbox](../glossary.md#c-sandbox) | A closed place to run code, with strict limits. | The closed place that runs the program is a sandbox. |
| [guard](../glossary.md#c-guard) | A check in code that stops a bad step. | The sum check is a guard. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab code-execution naive
```

Expect: a Measure line that names shares right to the cent. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 8<!-- from: docs/runs/code-execution.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab code-execution
```

Expect: the same two closing lines. The saved total for the pattern is 12<!-- from: docs/runs/code-execution.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** A refused import means the program used something outside the safe list. The check proves the total, not the split. A program can add up and still be unfair.

### Step 3: Read the numbers

There are three months of bills. Code works out every true share. It counts shares that are
right to the cent, out of 12. More is better.

| Version | Right shares |
| --- | --- |
| Model works it out | 8<!-- from: docs/runs/code-execution.json#naive.value --> |
| Model writes code | 12<!-- from: docs/runs/code-execution.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/code-execution.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/code-execution.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `check_shares`. Make it return an empty list. Then run the test:

```bash
uv run pytest tests/promises/test_code_execution.py
```

Expect: the test fails, because shares that do not add up are now accepted.

**Fix if stuck:** If the test still passes, check that your edit is inside `check_shares` in `src/agentic_patterns/patterns/p28_code_execution.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p28_code_execution.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p28_code_execution.py`. The promise test is `tests/promises/test_code_execution.py`. The saved numbers are in `docs/runs/code-execution.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** This sandbox stops mistakes, not attackers. Use a container or a virtual machine for code you do
not trust. Never give the program your keys or files.

**Next:** Go to [Load skills on demand](agent-skills.md). It keeps long rules out of the prompt.
