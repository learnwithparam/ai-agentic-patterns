# Set checkable goals

## 1. Hook & Goal

**The problem:** A nurse wants a study [plan](../glossary.md#c-plan) around her shifts. She has seven wishes, such as no study on
a night shift day.

The first try puts all the wishes in one request. The plan looks fine. It misses some of them.

**Your goal:** Run both ways on the same job. Compare this count: goals met. Then break the [guard](../glossary.md#c-guard) and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Check a study plan against clear goals.](../images/canvas/goal-setting.svg)

> **Shows:** how the pattern works in one picture: check a study plan against clear goals.

<!-- /canvas -->

Write each wish as a goal check in code. A goal check says yes or no.

1. The model drafts a plan.
2. Code runs all seven checks on it.
3. The failed goals and the reasons go back to the model.
4. After at most four rounds, code keeps the best plan. The checks act as a gate.

For example, a check finds study on the day after a night shift. The next draft moves it.

```mermaid
sequenceDiagram
    participant App as Your code
    participant Model
    App->>Model: draft a plan
    Model-->>App: plan
    alt a goal is not met
        App->>Model: say which goal and why
        Model-->>App: new plan
    else all goals met
        App->>App: keep the plan
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [goal check](../glossary.md#c-goal-check) | A test in code that says if one wish is met. | A goal check tests one wish. |
| [gate](../glossary.md#c-gate) | A check in code that work must pass. The model cannot talk its way past it. | Together they act as a gate. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab goal-setting naive
```

Expect: a Measure line that names goals met. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 13<!-- from: docs/runs/goal-setting.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab goal-setting
```

Expect: the same two closing lines. The saved total for the pattern is 15<!-- from: docs/runs/goal-setting.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** If a goal is still missed at the end, the rounds ran out. You get the best plan found.

### Step 3: Read the numbers

There are three shift plans with seven goals each. Code counts the goals met, out of 21.

| Version | Goals met |
| --- | --- |
| Ask once | 13<!-- from: docs/runs/goal-setting.json#naive.value --> |
| Check and draft again | 15<!-- from: docs/runs/goal-setting.json#pattern.value --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/goal-setting.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/goal-setting.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `unmet_goals`. Make it return an empty result. Then
run the test:

```bash
uv run pytest tests/promises/test_goal_setting.py
```

Expect: the test fails, because a plan that misses goals is now accepted.

**Fix if stuck:** If the test still passes, check that your edit is inside `unmet_goals` in `src/agentic_patterns/patterns/p11_goal_setting.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p11_goal_setting.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p11_goal_setting.py`. The promise test is `tests/promises/test_goal_setting.py`. The saved numbers are in `docs/runs/goal-setting.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** You must be able to write each goal as a test. A wish like "make it nice" cannot be
checked this way.

Each round costs one more call.

**Next:** Go to [Reason step by step](chain-of-thought.md). It gives the model room to work.
