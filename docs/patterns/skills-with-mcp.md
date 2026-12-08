# Attach tools to skills

## 1. Hook & Goal

**The problem:** A sports club desk handles courts, members, the shop and lessons. Each area has its own [tool](../glossary.md#c-tool)
server.

The first try connects them all and sends every tool each time. Most of them have nothing to do
with the request, but the model still reads them. That costs many tokens.

**Your goal:** Run both ways on the same job. Compare this count: tokens used (a wrong desk action adds 10000). Then break the guard and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Attach tools to skills.](../images/canvas/skills-with-mcp.svg)

> **Shows:** how the pattern works in one picture: attach tools to skills.

<!-- /canvas -->

Each skill owns one server. The model picks a skill, and your code opens only that server.

1. The model picks a skill from a short menu.
2. Your code connects to that skill's server and lists its tools.
3. A guard runs a tool only if it belongs to the open skill.

For example, a court booking never loads the shop tools.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [skill](../glossary.md#c-skill) | A short pack of rules for one kind of job. | A skill holds a short guide and its tools. |
| [MCP server](../glossary.md#c-mcp-server) | A program that offers tools over MCP. | The tools come from an MCP server. |
| [guard](../glossary.md#c-guard) | A check in code that stops a bad step. | Refusing other tools is a guard. |
| [tokens](../glossary.md#c-token) | A small piece of text that the model reads or writes. | Cost is counted in tokens. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab skills-with-mcp naive
```

Expect: a Measure line that names tokens used (a wrong desk action adds 10000). A line with the calls, tokens and cost follows. The saved total for this version is 31655<!-- from: docs/runs/skills-with-mcp.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab skills-with-mcp
```

Expect: the same two closing lines. The saved total for the pattern is 12253<!-- from: docs/runs/skills-with-mcp.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** A request that needs two areas fails with one skill. Let the model pick again. A wrong pick leaves the model without the tool it needs.

### Step 3: Read the numbers

There are three requests. Code logs every change the tools make. A wrong change adds a penalty of
10000 to the tokens used. Lower is better. In the saved run no penalty was added, so the gap is tokens alone.

| Version | Tokens plus penalties |
| --- | --- |
| All servers | 31655<!-- from: docs/runs/skills-with-mcp.json#naive.value --> |
| One skill's server | 12253<!-- from: docs/runs/skills-with-mcp.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/skills-with-mcp.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/skills-with-mcp.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `allowed`. Make it always return `True`. Then run the test:

```bash
uv run pytest tests/promises/test_skills_with_mcp.py
```

Expect: the test fails, because a tool from a closed skill is no longer refused.

**Fix if stuck:** If the test still passes, check that your edit is inside `allowed` in `src/agentic_patterns/patterns/p48_skills_with_mcp.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p48_skills_with_mcp.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p48_skills_with_mcp.py`. The promise test is `tests/promises/test_skills_with_mcp.py`. The saved numbers are in `docs/runs/skills-with-mcp.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** Opening one server at a time also limits what can go wrong. Still check changes to money or
members with a person.

**Next:** Go to [Build an MCP server](mcp-server.md). Now you write the server yourself.
