# Validate model output

## 1. Hook & Goal

**The problem:** A guest house gets booking emails. People write things like "the last Thursday of
March". Each email must become a record with dates, guests and a room.

The first try asks for the record and trusts any reply that can be read. Some records have the
wrong day or the wrong count.

**Your goal:** Run both ways on the same job. Compare this count: booking records fully correct. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Check each booking record with typed rules.](../images/canvas/pydantic-validation.svg)

> **Shows:** how the pattern works in one picture: check each booking record with typed rules.

<!-- /canvas -->

This is validation. Pydantic checks the record against typed rules.

1. The model fills in the record as structured output, with the date and the day.
2. Code checks the types and whether the fields agree with each other.
3. The exact errors go back to the model for another try.
4. After three failed tries, the email goes to a person.

For example, the record says Friday but the date is a Thursday. Code says so.

```mermaid
sequenceDiagram
    participant Desk as Your code
    participant Model
    Desk->>Model: read this email
    Model-->>Desk: record
    alt the fields do not agree
        Desk->>Model: here are the errors
        Model-->>Desk: new record
    else three tries failed
        Desk->>Desk: give it to a person
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [Validation](../glossary.md#c-validation) | A check that data has the right shape and makes sense. | Validation means checking data before you use it. |
| [retry](../glossary.md#c-retry) | Trying a failed step again. It only helps when the fault can pass. | A retry is one more try with the error named. |
| [structured output](../glossary.md#c-structured-output) | A reply in a fixed shape that your code can read. The model fills in the fields. | The record is structured output. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab pydantic-validation naive
```

Expect: a Measure line that names booking records fully correct. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 7<!-- from: docs/runs/pydantic-validation.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab pydantic-validation
```

Expect: the same two closing lines. The saved total for the pattern is 10<!-- from: docs/runs/pydantic-validation.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** A result of "needs_a_person" means no record passed. That is better than a wrong booking.

### Step 3: Read the numbers

There are eleven booking emails in three groups. A record counts only when every field is right.

| Version | Correct records |
| --- | --- |
| Trust the reply | 7<!-- from: docs/runs/pydantic-validation.json#naive.value --> |
| Check and retry | 10<!-- from: docs/runs/pydantic-validation.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/pydantic-validation.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/pydantic-validation.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `record_errors`. Make it return an empty list. Then
run the test:

```bash
uv run pytest tests/promises/test_pydantic_validation.py
```

Expect: the test fails, because a record with the wrong weekday now gets through.

**Fix if stuck:** If the test still passes, check that your edit is inside `record_errors` in `src/agentic_patterns/patterns/p22_pydantic_validation.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p22_pydantic_validation.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p22_pydantic_validation.py`. The promise test is `tests/promises/test_pydantic_validation.py`. The saved numbers are in `docs/runs/pydantic-validation.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The checks only find fields that disagree. A record can agree with itself and still be
wrong. That is why not every record is right in our run.

Each retry costs one more call.

**Next:** Go to [Orchestrate a workflow](workflow-orchestration.md). It runs steps in order, even after a crash.
