# Set checkable goals

## The problem

A nurse wants a study plan around her shifts. She has seven wishes, such as no study on
a night shift day.

The first try puts all the wishes in one request. The plan looks fine. It misses some of them.

## How it works

<!-- canvas -->
![Check a study plan against clear goals.](../images/canvas/goal-setting.svg)

Step through [Check a study plan against clear goals](https://canvas.learnwithparam.com/case.html#patterns-reasoning/1) one part at a time.
<!-- /canvas -->

Write each wish as a goal check in code. A goal check says yes or no.

1. The model drafts a plan.
2. Code runs all seven checks on it.
3. The failed goals and the reasons go back to the model.
4. After at most four rounds, code keeps the best plan. The checks act as a gate.

For example, a check finds study on the day after a night shift. The next draft moves it.

### The flow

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

### Concepts

- A [goal check](../glossary.md#c-goal-check) tests one wish.
- Together they act as a [gate](../glossary.md#c-gate).

## Run it

```bash
uv run lab goal-setting naive
uv run lab goal-setting
```

Add `--case 2` or `--case 3` to try the other cases.

## Prove it

There are three shift plans with seven goals each. Code counts the goals met, out of 21.

| Version | Goals met |
| --- | --- |
| Ask once | 13<!-- from: docs/runs/goal-setting.json#naive.value --> |
| Check and draft again | 15<!-- from: docs/runs/goal-setting.json#pattern.value --> |

Now break it. Open the pattern file and find `unmet_goals`. Make it return an empty result. Then
run the test:

```bash
uv run pytest tests/promises/test_goal_setting.py
```

The test fails, because a plan that misses goals is now accepted.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- If a goal is still missed at the end, the rounds ran out. You get the best plan found.

## What to watch for

You must be able to write each goal as a test. A wish like "make it nice" cannot be
checked this way.

Each round costs one more call.

## Where to go next

Go to [Reason step by step](chain-of-thought.md). It gives the model room to work.
