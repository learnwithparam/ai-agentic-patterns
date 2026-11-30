# Words used on these pages

Each word is defined once, here. For example, every page that says gate means the same thing.

### Concepts

<a id="c-prompt-chain"></a>
**Prompt chain.** A job split into steps. Each step gets the result of the step before it.

<a id="c-structured-output"></a>
**Structured output.** A reply in a fixed shape that your code can read. The model fills in the fields.

<a id="c-gate"></a>
**Gate.** A check in code that work must pass. The model cannot talk its way past it.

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
