# Coordinate through neighbours

## The problem

A warehouse picker needs the shortest walk from the door to a shelf. Walls block the way.

The first try asks the model to write the moves. The moves look sensible. They hit walls or take a
longer way round.

## How it works

<!-- canvas -->
![Route a picker with cellular rules.](../images/canvas/cellular-automata.svg)

Step through [Route a picker with cellular rules](https://canvas.learnwithparam.com/case.html#patterns-agents/6) one part at a time.
<!-- /canvas -->

Each floor square follows one cellular rule. The model only reads the request.

1. The model names the shelf as structured output.
2. The shelf square starts at distance zero.
3. Each round, open squares take one more than their nearest neighbour.
4. The picker always steps to a neighbour that is one closer.

For example, a picker asks for mugs. The model answers with a shelf letter. Code spreads numbers out from
that shelf until the door has one.

### The flow

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    participant Floor
    Code->>Model: which shelf holds this
    Model-->>Code: shelf letter
    Code->>Floor: spread distances round by round
    alt the door got a number
        Code->>Floor: walk downhill to the shelf
    else no open path
        Code->>Code: stop with an error
    end
```

### Concepts

- Each square follows a [cellular rule](../glossary.md#c-cellular-rule).
- The shelf letter arrives as [structured output](../glossary.md#c-structured-output).

## Run it

```bash
uv run lab cellular-automata naive
uv run lab cellular-automata
```

Add `--case 2` or `--case 3` for other floors.

## Prove it

There are three floors. A route counts only if it is legal and as short as possible. The most
possible is 3.

| Version | Shortest legal routes |
| --- | --- |
| Model writes the moves | 0<!-- from: docs/runs/cellular-automata.json#naive.value --> |
| Cellular rounds | 3<!-- from: docs/runs/cellular-automata.json#pattern.value --> |

Now break it. Open the pattern file and find `open_neighbours`. Make it treat walls as open squares. Then run the test:

```bash
uv run pytest tests/promises/test_cellular_automata.py
```

The test fails, because routes can now pass through walls.

## Stuck points

- A "no key found" message means the key file is missing. Copy the example file and paste your key.
- An error about no open path means walls close off the shelf.

## What to watch for

This job has an exact method, so code should do it. The model is still useful for reading
what the picker wants. Cellular rules suit grids. They do not suit open ended judgement.

## Where to go next

Go to [Talk across agents with A2A](a2a-protocol.md). It talks to an agent that another company runs.
