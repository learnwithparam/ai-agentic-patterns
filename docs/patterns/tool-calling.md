# Call tools

## 1. Hook & Goal

**The problem:** A courier has a long list of parcels. The boss asks how much cash is still to collect on
one route.

The first try pastes the whole list into the prompt. The model has to find rows and add them in its
head. Some of its totals are wrong.

**Your goal:** Run both ways on the same job. Compare this count: questions answered correctly. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Call tools to look up parcel facts.](../images/canvas/tool-calling.svg)

> **Shows:** how the pattern works in one picture: call tools to look up parcel facts.

<!-- /canvas -->

Give the model a tool. This is a function it may ask your code to run.

1. The model reads the question and asks for a lookup or a total.
2. Code runs it on the real records and sends back the result.
3. The model reads the result and answers. This is a tool loop.
4. A wrong name or a bad value comes back as an error message, not a crash.

For example, the model asks for the totals of route R3. Code does the adding.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [tool](../glossary.md#c-tool) | A job in your code that the model may ask you to run. | A tool is a function the model may ask for. |
| [tool loop](../glossary.md#c-tool-loop) | The model asks for a tool, reads the result, and goes on. | A tool loop repeats until the model can answer. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab tool-calling naive
```

Expect: a Measure line that names questions answered correctly. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 5<!-- from: docs/runs/tool-calling.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab tool-calling
```

Expect: the same two closing lines. The saved total for the pattern is 6<!-- from: docs/runs/tool-calling.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** The words "no answer within the turn limit" mean the model kept asking. It never answered.

### Step 3: Read the numbers

There are three cases with two questions each. Code works out the true figure from the records.

| Version | Correct answers |
| --- | --- |
| Paste the whole list | 5<!-- from: docs/runs/tool-calling.json#naive.value --> |
| Use tools | 6<!-- from: docs/runs/tool-calling.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/tool-calling.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/tool-calling.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `run_tool`. Make it return the result of the function with no error handling. Then
run the test:

```bash
uv run pytest tests/promises/test_tool_calling.py
```

Expect: the test fails, because a wrong tool request now crashes the program.

**Fix if stuck:** If the test still passes, check that your edit is inside `run_tool` in `src/agentic_patterns/patterns/p05_tool_calling.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p05_tool_calling.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p05_tool_calling.py`. The promise test is `tests/promises/test_tool_calling.py`. The saved numbers are in `docs/runs/tool-calling.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** A tool is only as good as its code and its short description. The model can still pick the
wrong tool or the wrong filter.

Give tools that read before you give tools that change things.

**Next:** Go to [Plan before you act](planning.md). It writes the [plan](../glossary.md#c-plan) before any work starts.
