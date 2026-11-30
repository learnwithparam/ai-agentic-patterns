# Validate model output

## The problem

A guest house gets booking emails. People write things like "the last Thursday of
March". Each email must become a record with dates, guests and a room.

The first try asks for the record and trusts any reply that can be read. Some records have the
wrong day or the wrong count.

## How it works

<!-- canvas -->
![Check each booking record with typed rules.](../images/canvas/pydantic-validation.svg)

Step through [Check each booking record with typed rules](https://canvas.learnwithparam.com/case.html#patterns-foundations/7) one part at a time.
<!-- /canvas -->

This is validation. Pydantic checks the record against typed rules.

1. The model fills in the record as structured output, with the date and the day.
2. Code checks the types and whether the fields agree with each other.
3. The exact errors go back to the model for another try.
4. After three failed tries, the email goes to a person.

For example, the record says Friday but the date is a Thursday. Code says so.

### The flow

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

### Concepts

- [Validation](../glossary.md#c-validation) means checking data before you use it.
- A [retry](../glossary.md#c-retry) is one more try with the error named.
- The record is [structured output](../glossary.md#c-structured-output).

## Run it

```bash
uv run lab pydantic-validation naive
uv run lab pydantic-validation
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are eleven booking emails in three groups. A record counts only when every field is right.

| Version | Correct records |
| --- | --- |
| Trust the reply | 7<!-- from: docs/runs/pydantic-validation.json#naive.value --> |
| Check and retry | 10<!-- from: docs/runs/pydantic-validation.json#pattern.value --> |

Now break it. Open the pattern file and find `record_errors`. Make it return an empty list. Then
run the test:

```bash
uv run pytest tests/promises/test_pydantic_validation.py
```

The test fails, because a record with the wrong weekday now gets through.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- A result of "needs_a_person" means no record passed. That is better than a wrong booking.

## What to watch for

The checks only find fields that disagree. A record can agree with itself and still be
wrong. That is why not every record is right in our run.

Each retry costs one more call.

## Where to go next

Go to [Orchestrate a workflow](workflow-orchestration.md). It runs steps in order, even after a crash.
