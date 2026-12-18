---
name: lattinus-add-module
description: Add a new uv workspace member (e.g. transformation/jaguar, transformation/mirage, sdk, collaboratory) to the Lattinus monorepo. Use whenever the user wants to create a new module, package, or layer in code, or asks how to add a workspace member.
---

# Add a workspace member

**Gate first:** confirm the layer needs its own versionable Python code and that work has really started
(not speculative). Cross-cutting layers (Observability, Managed Storage, Platform Management) are **not** members.
Ask the user if unsure.

## Choose the shape
- One module → directly at repo root (e.g. `sdk/`).
- Several independent lifecycles → grouping dir without `pyproject.toml` (e.g. `transformation/jaguar`, `transformation/mirage`).

## Steps (Case A / B)
```bash
mkdir -p <dir>/src/<package> <dir>/tests
touch <dir>/src/<package>/__init__.py
```
Create `<dir>/pyproject.toml`:
```toml
[project]
name = "lattinus-<name>"
version = "0.1.0"
requires-python = ">=3.14"
dependencies = []

[dependency-groups]
dev = ["pytest"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/<package>"]
```
Then at root: add `"<dir>"` to `[tool.uv.workspace] members` and `"<dir>/tests"` to `[tool.pytest.ini_options] testpaths`.
Add `tests/test_smoke.py` importing the package.

```bash
uv sync --all-packages
uv run python -c "import <package>"
uv run ruff check . && uv run ruff format --check . && uv run pytest
uv lock --check
```
Commit: `chore(<name>): add workspace member`. Create the module's playbook doc from the module template and keep status `Proposed`.
Update the "Current state" block in `.claude/CLAUDE.md`.
