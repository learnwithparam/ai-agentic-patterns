# AI Agentic Patterns

**AI Agent Patterns** for bootcamp students. Each pattern is a single, focused file demonstrating core agentic AI concepts. **Provider-agnostic** - works with 100+ LLM providers via litellm (Ollama, OpenAI, Gemini, Claude, Mistral, and more). Switch providers with a single environment variable - no code changes needed!

**This is teaching material, not a product.** The bar is that a learner can clone it and run it.
Optimise for a working first command and a clear error when something is missing, not for architecture.

## Running it

```bash
make help
make setup
make install
make run
make test
```

All targets: `help`, `setup`, `install`, `verify`, `clean`, `test`, `run`.

## Rules

- **Never break the first-run path.** A learner hitting an error in step one abandons the workshop.
  If you change setup, run it from a clean clone before calling it done.
- **Explanations belong in the README and in notebook prose**, not in long code comments. The code is
  the lesson; it should read as the clearest version of the idea.
- **No em dashes** in prose, per the house rules in
  `/Users/param/.claude/skills/lwp-shared/house-rules.md`.
- **Pin what you can.** A workshop that worked last term and breaks this term because an upstream
  package moved is the most common failure here.
