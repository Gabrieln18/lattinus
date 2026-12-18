---
description: Run the test suite (focused by default)
argument-hint: "[module|path]"
---

Run tests and report real results:
1. `uv run pytest` (whole workspace), or
2. `uv run --package lattinus-$ARGUMENTS pytest` when a module is given, or
3. `uv run pytest <path>` when a path is given.
Summarize failures with file paths. Do not mask failures.
