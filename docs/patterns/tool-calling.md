# Call tools

## The problem

A courier has a long list of parcels. The boss asks how much cash is still to collect on
one route.

The first try pastes the whole list into the prompt. The model has to find rows and add them in its
head. Some of its totals are wrong.

## How it works

<!-- canvas -->
![Call tools to look up parcel facts.](../images/canvas/tool-calling.svg)

Step through [Call tools to look up parcel facts](https://canvas.learnwithparam.com/case.html#patterns-foundations/5) one part at a time.
<!-- /canvas -->

Give the model a tool. This is a function it may ask your code to run.

1. The model reads the question and asks for a lookup or a total.
2. Code runs it on the real records and sends back the result.
3. The model reads the result and answers. This is a tool loop.
4. A wrong name or a bad value comes back as an error message, not a crash.

For example, the model asks for the totals of route R3. Code does the adding.

### The flow

```mermaid
sequenceDiagram
    participant Desk as Your code
    participant Model
    Desk->>Model: question and tool list
    Model-->>Desk: run totals for this route
    alt the request is good
        Desk->>Desk: filter and add
        Desk->>Model: the result
    else the request is wrong
        Desk->>Model: an error message
    end
    Model-->>Desk: answer
```

### Concepts

- A [tool](../glossary.md#c-tool) is a function the model may ask for.
- A [tool loop](../glossary.md#c-tool-loop) repeats until the model can answer.

## Run it

```bash
uv run lab tool-calling naive
uv run lab tool-calling
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are three cases with two questions each. Code works out the true figure from the records.

| Version | Correct answers |
| --- | --- |
| Paste the whole list | 5<!-- from: docs/runs/tool-calling.json#naive.value --> |
| Use tools | 6<!-- from: docs/runs/tool-calling.json#pattern.value --> |

Now break it. Open the pattern file and find `run_tool`. Make it return the result of the function with no error handling. Then
run the test:

```bash
uv run pytest tests/promises/test_tool_calling.py
```

The test fails, because a wrong tool request now crashes the program.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- If you see "no answer within the turn limit", the model kept asking and never answered.

## What to watch for

A tool is only as good as its code and its short description. The model can still pick the
wrong tool or the wrong filter.

Give tools that read before you give tools that change things.

## Where to go next

Go to [Plan before you act](planning.md). It writes the plan before any work starts.
