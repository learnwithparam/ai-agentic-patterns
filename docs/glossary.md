# Words used on these pages

Each word is defined once, here. For example, every page that says gate means the same thing.

### Concepts

<a id="c-prompt-chain"></a>
**Prompt chain.** A job split into steps. Each step gets the result of the step before it.

<a id="c-structured-output"></a>
**Structured output.** A reply in a fixed shape that your code can read. The model fills in the fields.

<a id="c-gate"></a>
**Gate.** A check in code that work must pass. The model cannot talk its way past it.

<a id="c-router"></a>
**Router.** A step that picks where a job should go. It does not do the job.

<a id="c-token"></a>
**Token.** A small piece of text that a model reads or writes. You pay for each one.

<a id="c-parallel-calls"></a>
**Parallel calls.** Calls that are sent at the same time. You wait for them together.

<a id="c-reflection"></a>
**Reflection.** The model checks its own draft and then writes it again.

<a id="c-tool"></a>
**Tool.** A function that the model may ask your code to run.

<a id="c-tool-loop"></a>
**Tool loop.** The model asks for a tool, reads the result, and goes on.

<a id="c-plan"></a>
**Plan.** A list of steps that is written before the work starts.

<a id="c-dependency"></a>
**Dependency.** One job that must be done before another can start.

<a id="c-validation"></a>
**Validation.** A check that data has the right shape and makes sense.

<a id="c-retry"></a>
**Retry.** One more try after something failed.

<a id="c-workflow"></a>
**Workflow.** Steps that your code runs in a set order.

<a id="c-journal"></a>
**Journal.** A saved list of the steps that are done.

<a id="c-state-machine"></a>
**State machine.** A set of states and the only moves between them.

<a id="c-event"></a>
**Event.** A thing that happened and may move the job on.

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

<a id="c-agent-loop"></a>
**Agent loop.** The model picks a move, sees the result, and picks again.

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
