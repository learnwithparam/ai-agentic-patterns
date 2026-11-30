# Break down a problem

## The problem

A caterer costs a wedding weekend. There are three meals and eight cost lines for each,
from food to the bar.

The first try asks one big question for the whole weekend. You might expect it to slip on some
lines. In our run it did very well.

## How it works

<!-- canvas -->
![Split a catering quote into small questions.](../images/canvas/problem-decomposition.svg)

Step through [Split a catering quote into small questions](https://canvas.learnwithparam.com/case.html#patterns-reasoning/4) one part at a time.
<!-- /canvas -->

This is decomposition. Each cost line gets its own question.

1. Code picks one cost line of one meal.
2. The model reads the order and only the rule for that line.
3. Code reads the answer. A missing answer is asked again, never counted as zero.
4. Code can then add the parts.

For example, the cake question carries the cake rule and nothing about the bar.

### The flow

```mermaid
sequenceDiagram
    participant Chef as Your code
    participant Model
    loop each cost line
        Chef->>Model: cost this one line
        Model-->>Chef: sums and an answer
        alt no answer line
            Chef->>Model: ask again
        end
    end
    Chef->>Chef: add the parts
```

### Concepts

- [Decomposition](../glossary.md#c-decomposition) means splitting a job into small parts.
- Every question costs more than one [token](../glossary.md#c-token).

## Run it

```bash
uv run lab problem-decomposition naive
uv run lab problem-decomposition
```

Add `--case 2` for the other weekend.

## Prove it

There are two weekends with 24 lines each. Code works out every line from the same rules.

The pattern did not win in a way you can trust. The gap is small, and in an earlier run it went
the other way.

| Version | Correct cost lines |
| --- | --- |
| One big question | 39<!-- from: docs/runs/problem-decomposition.json#naive.value --> |
| Many small questions | 41<!-- from: docs/runs/problem-decomposition.json#pattern.value --> |

The first try made 2<!-- from: docs/runs/problem-decomposition.json#naive.calls --> model calls. The pattern made 48<!-- from: docs/runs/problem-decomposition.json#pattern.calls -->.

Now break it. Open the pattern file and find `read_answer`. Make it return `0.0`. Then
run the test:

```bash
uv run pytest tests/promises/test_problem_decomposition.py
```

The test fails, because a part with no answer is now counted as zero.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- If you see "so no quote is sent", one part never gave an answer line. This is on purpose.

## What to watch for

The small questions used far more calls and tokens. They gave no clear gain here. Try one
question first and measure it.

Splitting still helps when one question is too big for the model. It also shows which part is wrong.
This job did not need it.

## Where to go next

Go to [Explore before you answer](exploration-discovery.md). It looks before it answers.
