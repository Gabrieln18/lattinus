---
paths:
  - "**/tests/**"
  - "**/*.py"
---
# Testing & Quality

- Test layout per module: `tests/{unit,integration,contract,e2e}/`. Every module has a smoke test
  (`import <package>`).
- Run `uv run ruff check .`, `uv run ruff format --check .`, `uv run pytest` before declaring work done.
- Unit tests: no network, no real credentials. Mock providers; use recorded fixtures for STAC responses.
- Contract tests protect `BaseConnector` and SDK adapters.
- E2E tests (M06) cover: discover → acquire → validate → identify → persist (via SDK) → retrieve.
- Test idempotency (same input twice) and quarantine paths explicitly.
- Prefer small, deterministic tests over broad flaky ones. No sleeps; inject clocks.
- Type hints everywhere in public APIs; Pydantic models for boundaries.
- Do not weaken or delete a failing test to make it pass; fix the cause or raise it.
