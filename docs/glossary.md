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
