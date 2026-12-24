---
name: lattinus-testing
description: Design and write tests for the Lattinus repository — unit, integration and contract tests, plus regression tests for bug fixes, in Python with pytest. Use whenever a task adds or changes logic, fixes a bug, asks for coverage or test strategy, or reviews test quality, even if the user does not say "test" explicitly. Also triggers on Portuguese requests such as "testar" or "escrever testes".
metadata:
  version: v1.0
  runtime: "Hermes Agent (lattinus-software-engineer)"
---

# Skill: lattinus-testing

Defines *how to test* in this repository. What counts as done lives in the refactoring and
implementation flow (`SOUL.md`, `AGENTS.md`); do not restate it here.

## When to use / not use

**Use:** new or changed logic; bug fixes; test strategy; test review; flaky test diagnosis.
**Do not use:** for data-quality checks inside pipelines (a pipeline concern, not a unit test) or
for AI/LLM evaluations.

## Inputs

- The task's acceptance criteria, inputs and constraints.
- Repository test configuration: `pyproject.toml` (`[tool.pytest.ini_options]`,
  `testpaths = ["ingestion/tests"]`). Follow it over defaults here.
- `references/` inside the relevant skill, only if the task needs more detail.

## Procedure

1. **Map criteria to tests.** For each acceptance criterion, name at least one test that proves it.
   Record the mapping in the change's evidence.
2. **Pick the level:**
   - *Unit:* pure logic, no I/O. Fast and numerous.
   - *Integration:* module boundaries, contracts, storage, serialization.
   - *Contract:* the interface a component exposes to the rest of the workspace (see
     `ingestion/tests/contract/`).
   - *End-to-end:* few, only for critical paths.
3. **Bug fix:** write the failing regression test first, confirm it fails for the right reason, then
   fix.
4. **Write tests** with Arrange / Act / Assert. One behavior per test. Name tests by behavior:
   `test_<unit>_<condition>_<expected>`.
5. **Isolate non-determinism:** inject the clock, seed randomness, use temporary directories, fake
   network and external services. No real network.
6. **Run** the suite locally and attach the output as evidence.
7. **Check test quality:** a test that cannot fail is not a test. Break the code once (or reason
   through it) to confirm the assertion catches it.

## Commands

| Run | Notes |
|------|-------|
| `uv run pytest` | Full suite from the repository root (`testpaths = ["ingestion/tests"]`) |
| `uv run pytest -x -q` | While iterating |
| `uv run --package lattinus-<member> pytest` | One workspace member, when focused on it |

If a runner or plugin is missing from the repository, ask for human approval before adding it
(`AGENTS.md` §7).

## Standards

- Deterministic: no network, wall-clock or unseeded randomness without isolation.
- Coverage never replaces meaningful assertions. Thresholds are `TBD`; do not invent them.
- Python: plain `assert`, `pytest.mark.parametrize` for variants, fixtures for setup, `tmp_path` and
  `monkeypatch` for isolation. No test-order dependencies.
- Respect `ruff` (line length 100, `E, F, I, B, UP`, double quotes) in test files too.
- Fixtures are small, synthetic and free of secrets, personal data and absolute local paths.
- Spatial fixtures declare CRS (EPSG), nodata and dtype explicitly.
- Never assert on exact free-text output from LLMs.
- Do not disable, skip or weaken an existing test to make a change pass. Report it instead.

## Checklist

- [ ] Every acceptance criterion maps to at least one test.
- [ ] Bug fixes include a regression test that failed before the fix.
- [ ] Tests pass locally; output attached.
- [ ] No network, wall-clock or unseeded randomness.
- [ ] No skipped or weakened tests without a recorded reason.
- [ ] Fixtures contain no sensitive data.

## Anti-patterns

- Asserting implementation details (private calls, internal order) instead of behavior.
- Shared mutable state between tests; reliance on execution order.
- `sleep()` to wait for results; broad `except` inside tests that hides failures.
- Mocking the unit under test; over-mocking that leaves nothing real exercised.
- Snapshot tests used as a substitute for understanding expected output.
- Chasing a coverage number.

## Escalate when

- Acceptance criteria are not testable as written.
- The only way to test requires network, production data or credentials.
- An existing test fails for reasons outside the task scope.
- Required test tooling is absent and not yet approved.
