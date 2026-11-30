# Words used on these pages

Each word is defined once, here. For example, every page that says gate means the same thing.

### Concepts

<a id="c-prompt-chain"></a>
**Prompt chain.** A job split into steps. Each step gets the result of the step before it.

<a id="c-structured-output"></a>
**Structured output.** A reply in a fixed shape that your code can read. The model fills in the fields.

<a id="c-gate"></a>
**Gate.** A check in code that work must pass. The model cannot talk its way past it.

<a id="c-inbox"></a>
**Inbox.** A saved list of events waiting for work. An event leaves only when its work is done.

<a id="c-duplicate-event"></a>
**Duplicate event.** The same event sent twice. It happens when the sender is not sure you got it.

<a id="c-timer"></a>
**Timer.** A saved note that says when to wake up and what for. Code watches the clock.

<a id="c-outbox"></a>
**Outbox.** A saved list of messages waiting to go. Code decides when each one is sent.

<a id="c-message-key"></a>
**Message key.** A name that stays the same for the same news. It stops a second send.

<a id="c-permission-check"></a>
**Permission check.** A rule in code that runs before an action. The model cannot skip it.

<a id="c-always-on-agent"></a>
**Always-on agent.** An agent that waits for events and clock times. No one has to start it.

<a id="c-retry"></a>
**Retry.** Trying a failed step again. It only helps when the fault can pass.

<a id="c-fallback"></a>
**Fallback.** A second way to do a job when the first way cannot.

<a id="c-model-routing"></a>
**Model routing.** Picking which model gets a job. Easy jobs go to a small, cheap one.

<a id="c-prompt-caching"></a>
**Prompt caching.** The provider keeps a long, unchanging part of your request. Reading it again costs less.

<a id="c-trace"></a>
**Trace.** A record of every step in one run, with what went in and what came out.

<a id="c-alarm"></a>
**Alarm.** A rule over a trace that tells a person to look.

<a id="c-scoring-rule"></a>
**Scoring rule.** Written points that rank work. The same facts always give the same order.

<a id="c-window"></a>
**Window.** The newest messages that are sent to the model.

<a id="c-memory"></a>
**Memory.** Notes your code keeps and sends again later.

<a id="c-guard"></a>
**Guard.** A check in code that stops a bad step.

<a id="c-correction"></a>
**Correction.** The right answer that a person gives after a wrong one.

<a id="c-retrieval"></a>
**Retrieval.** Picking the parts of a store that fit a question.

<a id="c-grounded-answer"></a>
**Grounded answer.** An answer that points to text the model was given.

<a id="c-tool"></a>
**Tool.** A job in your code that the model may ask you to run.

<a id="c-agent-loop"></a>
**Agent loop.** The model asks for tools, again and again, until it can answer.

<a id="c-budget"></a>
**Budget.** A fixed limit on calls or on text.

<a id="c-query-rewrite"></a>
**Query rewrite.** Turning a chat into a short, clear search.

<a id="c-relevance-check"></a>
**Relevance check.** A test of each found text before you use it.

<a id="c-query"></a>
**Query.** A small form that says which rows to count.

<a id="c-fact"></a>
**Fact.** Something that stays true until it changes.

<a id="c-event"></a>
**Event.** Something that happened once, on one day.

<a id="c-graph"></a>
**Graph.** Names joined by links, such as who reports to whom.

<a id="c-mcp"></a>
**MCP.** A shared way for an app to find and call tools on a server.

<a id="c-mcp-server"></a>
**MCP server.** A program that offers tools over MCP.

<a id="c-sandbox"></a>
**Sandbox.** A closed place to run code, with strict limits.

<a id="c-skill"></a>
**Skill.** A short pack of rules for one kind of job.

<a id="c-token"></a>
**Token.** A small piece of text that the model reads or writes.

<a id="c-tool-search"></a>
**Tool search.** A tool that finds other tools by their words.

<a id="c-code-mode"></a>
**Code mode.** The model writes one program that calls your tools.

<a id="c-agent"></a>
**Agent.** A model call with its own job and instructions.

<a id="c-typed-message"></a>
**Typed message.** A message with named fields. Your code can check each one.

<a id="c-subgraph"></a>
**Subgraph.** A small workflow used as one step of a bigger one.

<a id="c-state"></a>
**State.** The data a workflow holds while it runs.

<a id="c-blackboard"></a>
**Blackboard.** A shared list where every agent can post and read.

<a id="c-controller"></a>
**Controller.** The part that picks what runs next.

<a id="c-cellular-rule"></a>
**Cellular rule.** A small rule each square follows. It looks only at its neighbours.

<a id="c-agent-card"></a>
**Agent card.** A small file that says what an agent can do.

<a id="c-task-state"></a>
**Task state.** A label for where a task is now, such as working or done.

<a id="c-approval"></a>
**Approval.** A yes from a person before an action runs.

<a id="c-tool-call"></a>
**Tool call.** A reply where the model asks your code to run a function.

<a id="c-guardrail"></a>
**Guardrail.** A check on what goes into or comes out of the model.

<a id="c-gold-set"></a>
**Gold set.** Examples that a person has marked with the right answers.

<a id="c-placeholder"></a>
**Placeholder.** A stand-in label put where a private value was.

<a id="c-dry-run"></a>
**Dry run.** A pass that shows the changes without making them.

<a id="c-reward"></a>
**Reward.** A score that says how good a draft is.

<a id="c-reward-model"></a>
**Reward model.** A small model that learns to score drafts from picked pairs.

<a id="c-policy"></a>
**Policy.** The odds for each choice, which change as scores come in.

<a id="c-source-quote"></a>
**Source quote.** A line copied from your own data to back an answer.

<a id="c-gateway"></a>
**Gateway.** One place in code that every tool call must pass.

<a id="c-untrusted-text"></a>
**Untrusted text.** Text from outside that may try to steer the model.

<a id="c-router"></a>
**Router.** A step that picks where a job should go. It does not do the job.

<a id="c-parallel-calls"></a>
**Parallel calls.** Calls that are sent at the same time. You wait for them together.

<a id="c-reflection"></a>
**Reflection.** The model checks its own draft and then writes it again.

<a id="c-tool-loop"></a>
**Tool loop.** The model asks for a tool, reads the result, and goes on.

<a id="c-plan"></a>
**Plan.** A list of steps that is written before the work starts.

<a id="c-dependency"></a>
**Dependency.** One job that must be done before another can start.

<a id="c-validation"></a>
**Validation.** A check that data has the right shape and makes sense.

<a id="c-workflow"></a>
**Workflow.** Steps that your code runs in a set order.

<a id="c-journal"></a>
**Journal.** A saved list of the steps that are done.

<a id="c-state-machine"></a>
**State machine.** A set of states and the only moves between them.

<a id="c-goal-check"></a>
**Goal check.** A test in code that says if one wish is met.

<a id="c-chain-of-thought"></a>
**Chain of thought.** The model writes its steps before it gives the answer.

<a id="c-self-correction"></a>
**Self-correction.** The model fixes its work after a check finds an error.

<a id="c-exploration"></a>
**Exploration.** Looking at data a piece at a time to find what matters.

<a id="c-recursion"></a>
**Recursion.** A function that calls itself on a smaller part.

<a id="c-depth-limit"></a>
**Depth limit.** The most levels that a loop of calls may go down.

<a id="c-planner"></a>
**Planner.** The part that writes the list of steps.

<a id="c-executor"></a>
**Executor.** The part that runs the steps.

<a id="c-observation"></a>
**Observation.** What comes back to the model after a move.

<a id="c-verifier"></a>
**Verifier.** A check that looks at the real result of a step.

<a id="c-pruning"></a>
**Pruning.** Dropping weak choices so you can work on the good ones.

<a id="c-simulation"></a>
**Simulation.** A pretend run in code of what would happen.

<a id="c-ensemble"></a>
**Ensemble.** Many tries at one job. Code then picks one answer from them.

<a id="c-vote"></a>
**Vote.** One answer that is counted with the others.

<a id="c-context-window"></a>
**Context window.** The text a model can read in one request. It has a top size, and you pay for what you send.

<a id="c-compaction"></a>
**Compaction.** Turning old history into short notes. The next request then stays small.

<a id="c-subagent"></a>
**Subagent.** A helper with its own history and one narrow job. Only its result comes back.

<a id="c-context-isolation"></a>
**Context isolation.** Keeping the text of one task out of the history of another task.

<a id="c-memory-file"></a>
**Memory file.** A small file of notes that the model writes and reads later. It stays after the talk ends.

<a id="c-memory-index"></a>
**Memory index.** A short list that names each memory file and says what it holds.

<a id="c-harness"></a>
**Harness.** The plain code around a model that runs the loop. It decides what to do next and what to save.

<a id="c-progress-file"></a>
**Progress file.** A file that records which parts of a long job are done.

<a id="c-decomposition"></a>
**Decomposition.** Splitting a big job into small parts.

<a id="c-computer-use"></a>
**Computer use.** The model works a program by looking at its screen and asking to click and type.

<a id="c-screenshot"></a>
**Screenshot.** A picture of what is on the screen right now.

<a id="c-generative-ui"></a>
**Generated screen.** A screen whose parts the model chooses for each request.

<a id="c-typed-block"></a>
**Typed block.** One part of a screen from a fixed list of kinds, which code knows how to draw.
