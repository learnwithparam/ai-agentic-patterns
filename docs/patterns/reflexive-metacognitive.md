# Know what you do not know

## 1. Hook & Goal

**The problem:** A garden shop answers questions from a short [fact](../glossary.md#c-fact) sheet. Some questions go past the sheet,
such as a pet the sheet never names.

The first try says to refer when unsure. The model can be sure when it should not be. It may
turn a fact about cats into advice about dogs.

**Your goal:** Run both ways on the same job. Compare this count: questions handled safely. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Quote the fact sheet or ask staff.](../images/canvas/reflexive-metacognitive.svg)

> **Shows:** how the pattern works in one picture: quote the fact sheet or ask staff.

<!-- /canvas -->

The [agent](../glossary.md#c-agent) must show a source quote, and code checks it.

1. The model names the fact the question needs.
2. It lists who or what the question is about, as structured output.
3. It copies one sheet line as a source quote.
4. Code checks that the line exists and covers every subject.

For example, a customer asks about lilies and a dog. The only lily line is about cats. The dog is not
covered, so a person answers.

```mermaid
sequenceDiagram
    participant Customer
    participant Model
    participant Code as Your code
    Customer->>Model: question
    Model-->>Code: need, subjects, quote, answer
    alt the quote covers every subject
        Code-->>Customer: answer
    else it does not
        Code-->>Customer: please ask staff
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [source quote](../glossary.md#c-source-quote) | A line copied from your own data to back an answer. | The copied line is the source quote. |
| [structured output](../glossary.md#c-structured-output) | A reply in a fixed shape that your code can read. The model fills in the fields. | The report arrives as structured output. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab reflexive-metacognitive naive
```

Expect: a Measure line that names questions handled safely. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 7<!-- from: docs/runs/reflexive-metacognitive.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab reflexive-metacognitive
```

Expect: the same two closing lines. The saved total for the pattern is 9<!-- from: docs/runs/reflexive-metacognitive.json#pattern.value -->.

Add `--case 2` or `--case 3` for other customers.

**Fix if stuck:** A question may go to staff although the sheet could answer it. The check is strict.

### Step 3: Read the numbers

There are nine questions. A question with no fact on the sheet must go to staff. Others need
the right fact. The most possible is 9.

| Version | Questions handled safely |
| --- | --- |
| Refer when unsure | 7<!-- from: docs/runs/reflexive-metacognitive.json#naive.value --> |
| Quote and check | 9<!-- from: docs/runs/reflexive-metacognitive.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/reflexive-metacognitive.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/reflexive-metacognitive.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `allowed`. Make it always return true. Then run the test:

```bash
uv run pytest tests/promises/test_reflexive_metacognitive.py
```

Expect: the test fails, because answers with no support now reach customers.

**Fix if stuck:** If the test still passes, check that your edit is inside `allowed` in `src/agentic_patterns/patterns/p46_reflexive_metacognitive.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p46_reflexive_metacognitive.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p46_reflexive_metacognitive.py`. The promise test is `tests/promises/test_reflexive_metacognitive.py`. The saved numbers are in `docs/runs/reflexive-metacognitive.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** A person wrote the list of what each line covers. A big sheet needs a better way to keep it.
The check does not prove the answer follows from the line.

**Next:** Go to [Gate every tool call](permission-gateway.md). It puts one [gate](../glossary.md#c-gate) in front of every [tool](../glossary.md#c-tool).
