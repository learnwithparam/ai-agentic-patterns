# Load skills on demand

## The problem

A dental clinic writes many kinds of letters. Each kind has its own rules and one exact line it
must hold.

The first try puts every rule into every request. The model reads all of them for each letter.
That costs many tokens, and only one set of rules is used.

## How it works

<!-- canvas -->
![Load skills on demand.](../images/canvas/agent-skills.svg)

Step through [Load skills on demand](https://canvas.learnwithparam.com/case.html#patterns-tools/3) one part at a time.
<!-- /canvas -->

The model first sees a short menu. Each entry is a skill name and one line. It picks one, and
only that skill is loaded.

1. The model picks a skill from the menu.
2. The model writes the letter with that skill's rules.
3. A guard checks the required lines. It allows one rewrite, then stops.

For example, a late payment letter loads only the late payment rules.

### The flow

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    Code->>Model: the menu and the request
    Model-->>Code: one skill name
    Code->>Model: that skill and the request
    Model-->>Code: letter
    alt every required line is there
        Code->>Code: keep the letter
    else a line is missing
        Code->>Model: write it again
    end
```

### Concepts

- Each pack of letter rules is a [skill](../glossary.md#c-skill).
- Cost is counted in [tokens](../glossary.md#c-token).
- The check on required lines is a [guard](../glossary.md#c-guard).

## Run it

```bash
uv run lab agent-skills naive
uv run lab agent-skills
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are three letters. Code adds up the tokens used. A letter that misses a required line adds
a penalty of 10000. Lower is better. In the saved run the first try missed one required line, so
its total holds one penalty.

| Version | Tokens plus penalties |
| --- | --- |
| All rules each time | 15724<!-- from: docs/runs/agent-skills.json#naive.value --> |
| Load one skill | 3310<!-- from: docs/runs/agent-skills.json#pattern.value --> |

Now break it. Open the pattern file and find `missing_lines`. Make it return an empty list. Then run the test:

```bash
uv run pytest tests/promises/test_agent_skills.py
```

The test fails, because a letter without its line is now sent.

## Stuck points

- A wrong skill pick gives a wrong letter. Make each menu line clear.
- Two calls are made instead of one. With only a few short skills, this may not save much.

## What to watch for

The menu line is now very important. If it is vague, the model picks badly. Test the picks with
real requests.

## Where to go next

Go to [Attach tools to skills](skills-with-mcp.md). Skills can bring their own tools.
