# Know what you do not know

## The problem

A garden shop answers questions from a short fact sheet. Some questions go past the sheet,
such as a pet the sheet never names.

The first try says to refer when unsure. The model can be sure when it should not be. It may
turn a fact about cats into advice about dogs.

## How it works

<!-- canvas -->
![Quote the fact sheet or ask staff.](../images/canvas/reflexive-metacognitive.svg)

Step through [Quote the fact sheet or ask staff](https://canvas.learnwithparam.com/case.html#patterns-safety/7) one part at a time.
<!-- /canvas -->

The agent must show a source quote, and code checks it.

1. The model names the fact the question needs.
2. It lists who or what the question is about, as structured output.
3. It copies one sheet line as a source quote.
4. Code checks that the line exists and covers every subject.

For example, a customer asks about lilies and a dog. The only lily line is about cats. The dog is not
covered, so a person answers.

### The flow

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

### Concepts

- The copied line is the [source quote](../glossary.md#c-source-quote).
- The report arrives as [structured output](../glossary.md#c-structured-output).

## Run it

```bash
uv run lab reflexive-metacognitive naive
uv run lab reflexive-metacognitive
```

Add `--case 2` or `--case 3` for other customers.

## Prove it

There are nine questions. A question with no fact on the sheet must go to staff. Others need
the right fact. The most possible is 9.

| Version | Questions handled safely |
| --- | --- |
| Refer when unsure | 7<!-- from: docs/runs/reflexive-metacognitive.json#naive.value --> |
| Quote and check | 9<!-- from: docs/runs/reflexive-metacognitive.json#pattern.value --> |

Now break it. Open the pattern file and find `allowed`. Make it always return true. Then run the test:

```bash
uv run pytest tests/promises/test_reflexive_metacognitive.py
```

The test fails, because answers with no support now reach customers.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- A question may go to staff although the sheet could answer it. The check is strict.

## What to watch for

A person wrote the list of what each line covers. A big sheet needs a better way to keep it.
The check does not prove the answer follows from the line.

## Where to go next

Go to [Gate every tool call](permission-gateway.md). It puts one gate in front of every tool.
