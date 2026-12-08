# Agentic Patterns

One agentic pattern per file. This is teaching material: a learner clones it, runs `uv sync`, and
every pattern runs. Never break that first run.

## Commands

```bash
uv sync                 # private environment in .venv
uv run lab              # list every pattern
uv run lab <slug> naive # the version that goes wrong
uv run lab <slug>       # the pattern
uv run check            # the one gate, offline, also in CI
uv run check <slug>     # the gate for the patterns you are writing
uv run verify <slug>    # paid: writes docs/runs/<slug>.json
uv run python scripts/readme.py   # rebuild the README from the roadmap
```

## Adding or changing a pattern

`prompt-chaining` is the example to copy. A pattern is four files plus one roadmap row:

- `src/agentic_patterns/roadmap.py`: slug, title and a job no other pattern uses.
- `src/agentic_patterns/patterns/p<number>_<slug>.py`: `naive`, `pattern`, `measure`, `CASES`,
  `MEASURE`, `BETTER`, `GUARD`, `BROKEN`. Data goes after `# PART 2`.
- `tests/promises/test_<slug>.py`: plain functions with no arguments, using `fake_model`. They must
  fail when the guard is broken.
- `docs/patterns/<slug>.md`: copy the five parts (`## 1. Hook & Goal` to `## 5. Self-Check`). New words go in `docs/glossary.md`.

## Rules

- `llm.py` is the only file that calls a model or names one. Do not send sampling settings.
- Code computes the measure. A model never grades its own work.
- The naive version must be a fair first try, not a weak one.
- A small gap can set `REPEATS`: every case then runs that many times and the page says so.
- Never rerun for a better number. A pattern that does not beat naive sets `NO_WIN` with the
  reason, and its page says it did not win.
- Numbers on a page come from a saved run and carry a from-comment.
- Drawings are written by the `lwp-canvas` repo. Never edit the SVG files here.
- No em dashes. Pages are plain English, and the gate enforces it.
