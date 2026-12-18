---
description: Run lint, format check, tests, and lock check
argument-hint: "[module]"
---

Run, in order, and report real results:
1. `uv run ruff check .`
2. `uv run ruff format --check .`
3. `uv run pytest` (if $ARGUMENTS is given, use `uv run --package lattinus-$ARGUMENTS pytest`)
4. `uv lock --check`
Summarize failures with file paths and propose fixes. Do not mask failures.
