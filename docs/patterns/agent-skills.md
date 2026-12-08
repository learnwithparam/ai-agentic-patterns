# Load skills on demand

## 1. Hook & Goal

**The problem:** A dental clinic writes many kinds of letters. Each kind has its own rules and one exact line it
must hold.

The first try puts every rule into every request. The model reads all of them for each letter.
That costs many tokens, and only one set of rules is used.

**Your goal:** Run both ways on the same job. Compare this count: tokens used (a letter that breaks its rules adds 10000). Then break the guard and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Load skills on demand.](../images/canvas/agent-skills.svg)

> **Shows:** how the pattern works in one picture: load skills on demand.

<!-- /canvas -->

The model first sees a short menu. Each entry is a skill name and one line. It picks one, and
only that skill is loaded.

1. The model picks a skill from the menu.
2. The model writes the letter with that skill's rules.
3. A guard checks the required lines. It allows one rewrite, then stops.

For example, a late payment letter loads only the late payment rules.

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

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [skill](../glossary.md#c-skill) | A short pack of rules for one kind of job. | Each pack of letter rules is a skill. |
| [tokens](../glossary.md#c-token) | A small piece of text that the model reads or writes. | Cost is counted in tokens. |
| [guard](../glossary.md#c-guard) | A check in code that stops a bad step. | The check on required lines is a guard. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab agent-skills naive
```

Expect: a Measure line that names tokens used (a letter that breaks its rules adds 10000). A line with the calls, tokens and cost follows. The saved total for this version is 15724<!-- from: docs/runs/agent-skills.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab agent-skills
```

Expect: the same two closing lines. The saved total for the pattern is 3310<!-- from: docs/runs/agent-skills.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** A wrong skill pick gives a wrong letter. Make each menu line clear. Two calls are made instead of one. With only a few short skills, this may not save much.

### Step 3: Read the numbers

There are three letters. Code adds up the tokens used. A letter that misses a required line adds
a penalty of 10000. Lower is better. In the saved run the first try missed one required line, so
its total holds one penalty.

| Version | Tokens plus penalties |
| --- | --- |
| All rules each time | 15724<!-- from: docs/runs/agent-skills.json#naive.value --> |
| Load one skill | 3310<!-- from: docs/runs/agent-skills.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/agent-skills.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/agent-skills.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `missing_lines`. Make it return an empty list. Then run the test:

```bash
uv run pytest tests/promises/test_agent_skills.py
```

Expect: the test fails, because a letter without its line is now sent.

**Fix if stuck:** If the test still passes, check that your edit is inside `missing_lines` in `src/agentic_patterns/patterns/p47_agent_skills.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p47_agent_skills.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p47_agent_skills.py`. The promise test is `tests/promises/test_agent_skills.py`. The saved numbers are in `docs/runs/agent-skills.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The menu line is now very important. If it is vague, the model picks badly. Test the picks with
real requests.

**Next:** Go to [Attach tools to skills](skills-with-mcp.md). Skills can bring their own [tools](../glossary.md#c-tool).
