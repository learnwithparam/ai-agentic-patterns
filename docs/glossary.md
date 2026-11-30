# Words used on these pages

Each word is defined once, here. For example, every page that says gate means the same thing.

### Concepts

<a id="c-prompt-chain"></a>
**Prompt chain.** A job split into steps. Each step gets the result of the step before it.

<a id="c-structured-output"></a>
**Structured output.** A reply in a fixed shape that your code can read. The model fills in the fields.

<a id="c-gate"></a>
**Gate.** A check in code that work must pass. The model cannot talk its way past it.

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

<a id="c-source-quote"></a>
**Source quote.** A line copied from your own data to back an answer.

<a id="c-gateway"></a>
**Gateway.** One place in code that every tool call must pass.

<a id="c-untrusted-text"></a>
**Untrusted text.** Text from outside that may try to steer the model.
