# Agentic Patterns

Each pattern starts with a job that goes wrong. Then one idea fixes it. Code measures the change.
For example, one big prompt can lose a detail that short steps keep.

## Start here

You need [uv](https://docs.astral.sh/uv/) and a key for a model.

```bash
uv sync
cp env.example .env
uv run lab
uv run lab prompt-chaining naive
uv run lab prompt-chaining
```

Paste your key into the new file before the last two lines. `uv sync` sets up a separate space
for this project in this folder. It cannot mix with your other projects.

Add `--case 2` to try another input. To check your own edits, run `uv run check`. It needs no key.
To measure every pattern again with a real model, run `uv run verify`. That one costs money.

## The patterns

### Foundations

| Pattern | Job | Run |
| --- | --- | --- |
| [Chain prompts](docs/patterns/prompt-chaining.md) | Turn a client brief into a quote draft. | `uv run lab prompt-chaining` |
| [Route requests](docs/patterns/routing.md) | Send each gym member message to the right desk. | `uv run lab routing` |
| [Run calls in parallel](docs/patterns/parallelization.md) | Write the copy for a new menu item. | `uv run lab parallelization` |
| [Review your own draft](docs/patterns/reflection.md) | Write a job ad that follows house rules. | `uv run lab reflection` |
| [Call tools](docs/patterns/tool-calling.md) | Answer parcel questions from a courier system. | `uv run lab tool-calling` |
| [Plan before you act](docs/patterns/planning.md) | Plan the opening week of a bakery. | `uv run lab planning` |
| [Validate model output](docs/patterns/pydantic-validation.md) | Read booking emails into records. | `uv run lab pydantic-validation` |
| [Orchestrate a workflow](docs/patterns/workflow-orchestration.md) | Onboard a new tenant. | `uv run lab workflow-orchestration` |
| [Control flow with states](docs/patterns/state-machines.md) | Move a car repair to pickup. | `uv run lab state-machines` |

### Reasoning

| Pattern | Job | Run |
| --- | --- | --- |
| [Set checkable goals](docs/patterns/goal-setting.md) | Draft a study plan around nurse shifts. | `uv run lab goal-setting` |
| [Reason step by step](docs/patterns/chain-of-thought.md) | Price a theme park group visit. | `uv run lab chain-of-thought` |
| [Correct mistakes from errors](docs/patterns/self-correction.md) | Clean a supplier price list. | `uv run lab self-correction` |
| [Break down a problem](docs/patterns/problem-decomposition.md) | Cost a wedding catering order. | `uv run lab problem-decomposition` |
| [Explore before you answer](docs/patterns/exploration-discovery.md) | Find why cafe profit fell. | `uv run lab exploration-discovery` |
| [Recurse into sub-tasks](docs/patterns/recursive-agents.md) | Total the parts for a garden shed. | `uv run lab recursive-agents` |
| [Split planning from doing](docs/patterns/plan-executor.md) | Prepare a conference room. | `uv run lab plan-executor` |
| [Reason with observations](docs/patterns/react.md) | Trace a missing pharmacy delivery. | `uv run lab react` |
| [Verify every step](docs/patterns/pev.md) | Move a gym plan to a new branch. | `uv run lab pev` |
| [Search many reasoning paths](docs/patterns/tree-of-thoughts.md) | Seat wedding guests apart. | `uv run lab tree-of-thoughts` |
| [Simulate before acting](docs/patterns/mental-loop.md) | Reorder stock for a florist. | `uv run lab mental-loop` |
| [Vote across answers](docs/patterns/ensemble.md) | Grade damage on a rental return. | `uv run lab ensemble` |

### Memory and knowledge

| Pattern | Job | Run |
| --- | --- | --- |
| [Manage conversation memory](docs/patterns/memory-management.md) | Track a diner's allergies. | `uv run lab memory-management` |
| [Learn from corrections](docs/patterns/learning-adaptation.md) | File expenses the house way. | `uv run lab learning-adaptation` |
| [Answer from documents](docs/patterns/knowledge-retrieval.md) | Answer from a holiday policy. | `uv run lab knowledge-retrieval` |
| [Search until the answer is found](docs/patterns/agentic-rag.md) | Answer warranty questions. | `uv run lab agentic-rag` |
| [Rewrite vague questions](docs/patterns/query-rewriter.md) | Search a library from a chat. | `uv run lab query-rewriter` |
| [Check retrieved text](docs/patterns/relevancy-check.md) | Answer parents from school notices. | `uv run lab relevancy-check` |
| [Compute answers with code](docs/patterns/data-processing.md) | Report market stall sales. | `uv run lab data-processing` |
| [Separate events from facts](docs/patterns/episodic-semantic-memory.md) | Remember a pet owner. | `uv run lab episodic-semantic-memory` |
| [Link facts in a graph](docs/patterns/graph-memory.md) | Find who approves charity spend. | `uv run lab graph-memory` |

### Tools and MCP

| Pattern | Job | Run |
| --- | --- | --- |
| [Connect tools over MCP](docs/patterns/mcp.md) | Check seats at a community theatre. | `uv run lab mcp` |
| [Run model code safely](docs/patterns/code-execution.md) | Split a shared house's bills. | `uv run lab code-execution` |
| [Load skills on demand](docs/patterns/agent-skills.md) | Write letters for a dental clinic. | `uv run lab agent-skills` |
| [Attach tools to skills](docs/patterns/skills-with-mcp.md) | Handle desk tasks at a sports club. | `uv run lab skills-with-mcp` |
| [Build an MCP server](docs/patterns/mcp-server.md) | Share a bike shop's service records. | `uv run lab mcp-server` |
| [Search a large tool set](docs/patterns/tool-search.md) | Serve a city help line. | `uv run lab tool-search` |
| [Write code that calls tools](docs/patterns/code-mode.md) | Chase invoices for a print shop. | `uv run lab code-mode` |
| [Use a computer by its screen](docs/patterns/computer-use.md) | Move bookings at a barber shop. | `uv run lab computer-use` |
| [Generate screens from typed blocks](docs/patterns/generative-ui.md) | Show free campsite pitches. | `uv run lab generative-ui` |

### Many agents

| Pattern | Job | Run |
| --- | --- | --- |
| [Split work across agents](docs/patterns/multi-agent.md) | Produce a walking tour leaflet. | `uv run lab multi-agent` |
| [Pass typed messages](docs/patterns/inter-agent-communication.md) | Hand over a flower order. | `uv run lab inter-agent-communication` |
| [Nest one workflow inside another](docs/patterns/subgraphs.md) | Check a credit union loan. | `uv run lab subgraphs` |
| [Share a blackboard](docs/patterns/blackboard.md) | Diagnose a faulty greenhouse. | `uv run lab blackboard` |
| [Choose the next agent](docs/patterns/meta-controller.md) | Prepare an estate agent listing. | `uv run lab meta-controller` |
| [Coordinate through neighbours](docs/patterns/cellular-automata.md) | Route warehouse pickers. | `uv run lab cellular-automata` |
| [Talk across agents with A2A](docs/patterns/a2a-protocol.md) | Get a freight partner price. | `uv run lab a2a-protocol` |

### Safety and quality

| Pattern | Job | Run |
| --- | --- | --- |
| [Ask a person first](docs/patterns/human-in-loop.md) | Refund guests at a holiday park. | `uv run lab human-in-loop` |
| [Guard input and output](docs/patterns/guardrails.md) | Answer savings club members. | `uv run lab guardrails` |
| [Evaluate with a gold set](docs/patterns/evaluation.md) | Tag laundrette reviews. | `uv run lab evaluation` |
| [Hide personal data](docs/patterns/anonymization.md) | Summarise tenant complaints. | `uv run lab anonymization` |
| [Preview before you change](docs/patterns/dry-run.md) | Clean a club mailing list. | `uv run lab dry-run` |
| [Improve from scored feedback](docs/patterns/rlhf.md) | Write optician reminders. | `uv run lab rlhf` |
| [Know what you do not know](docs/patterns/reflexive-metacognitive.md) | Advise at a garden shop. | `uv run lab reflexive-metacognitive` |
| [Gate every tool call](docs/patterns/permission-gateway.md) | Run a school's accounts. | `uv run lab permission-gateway` |
| [Isolate untrusted text](docs/patterns/untrusted-input.md) | Read supplier emails. | `uv run lab untrusted-input` |

### Context engineering

| Pattern | Job | Run |
| --- | --- | --- |
| [Compact a long history](docs/patterns/context-compaction.md) | Support a broadband fault call. | `uv run lab context-compaction` |
| [Isolate work in subagents](docs/patterns/subagent-isolation.md) | Compare quotes from movers. | `uv run lab subagent-isolation` |
| [Keep memory in files](docs/patterns/file-memory.md) | Track a home renovation. | `uv run lab file-memory` |
| [Resume long runs](docs/patterns/long-running-harness.md) | Catalogue donated museum photos. | `uv run lab long-running-harness` |

### Always-on

| Pattern | Job | Run |
| --- | --- | --- |
| [Queue events in an inbox](docs/patterns/event-inbox.md) | Handle storage door alerts. | `uv run lab event-inbox` |
| [Set your own timers](docs/patterns/self-timers.md) | Follow up on unpaid class fees. | `uv run lab self-timers` |
| [Send through an outbox](docs/patterns/outbox.md) | Warn farmers about weather. | `uv run lab outbox` |
| [Run an always-on teammate](docs/patterns/always-on-teammate.md) | Keep a nursery day on track. | `uv run lab always-on-teammate` |

### Production

| Pattern | Job | Run |
| --- | --- | --- |
| [Recover from failures](docs/patterns/exception-handling.md) | Book taxis on a flaky system. | `uv run lab exception-handling` |
| [Cut model cost](docs/patterns/resource-optimization.md) | Triage insurance broker post. | `uv run lab resource-optimization` |
| [Trace every call](docs/patterns/monitoring.md) | Watch a phone shop's chat helper. | `uv run lab monitoring` |
| [Rank work by rules](docs/patterns/prioritization.md) | Order a plumber's jobs. | `uv run lab prioritization` |
