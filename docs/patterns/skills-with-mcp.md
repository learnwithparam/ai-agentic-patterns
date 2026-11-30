# Attach tools to skills

## The problem

A sports club desk handles courts, members, the shop and lessons. Each area has its own tool
server.

The first try connects them all and sends every tool each time. Most of them have nothing to do
with the request, but the model still reads them. That costs many tokens.

## How it works

<!-- canvas -->
![Attach tools to skills.](../images/canvas/skills-with-mcp.svg)

Step through [Attach tools to skills](https://canvas.learnwithparam.com/case.html#patterns-tools/4) one part at a time.
<!-- /canvas -->

Each skill owns one server. The model picks a skill, and your code opens only that server.

1. The model picks a skill from a short menu.
2. Your code connects to that skill's server and lists its tools.
3. A guard runs a tool only if it belongs to the open skill.

For example, a court booking never loads the shop tools.

### The flow

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    participant Server
    Code->>Model: the menu and the request
    Model-->>Code: one skill name
    Code->>Server: list your tools
    Server-->>Code: tools
    Code->>Model: request and these tools
    Model-->>Code: call a tool
    alt the tool is from this skill
        Code->>Server: run it
    else it is not
        Code->>Model: refuse it
    end
```

### Concepts

- A [skill](../glossary.md#c-skill) holds a short guide and its tools.
- The tools come from an [MCP server](../glossary.md#c-mcp-server).
- Refusing other tools is a [guard](../glossary.md#c-guard).
- Cost is counted in [tokens](../glossary.md#c-token).

## Run it

```bash
uv run lab skills-with-mcp naive
uv run lab skills-with-mcp
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are three requests. Code logs every change the tools make. A wrong change adds a penalty of
10000 to the tokens used. Lower is better. In the saved run no penalty was added, so the gap is tokens alone.

| Version | Tokens plus penalties |
| --- | --- |
| All servers | 31655<!-- from: docs/runs/skills-with-mcp.json#naive.value --> |
| One skill's server | 12253<!-- from: docs/runs/skills-with-mcp.json#pattern.value --> |

Now break it. Open the pattern file and find `allowed`. Make it always return `True`. Then run the test:

```bash
uv run pytest tests/promises/test_skills_with_mcp.py
```

The test fails, because a tool from a closed skill is no longer refused.

## Stuck points

- A request that needs two areas fails with one skill. Let the model pick again.
- A wrong pick leaves the model without the tool it needs.

## What to watch for

Opening one server at a time also limits what can go wrong. Still check changes to money or
members with a person.

## Where to go next

Go to [Build an MCP server](mcp-server.md). Now you write the server yourself.
