---
paths:
  - "**/*.py"
  - "**/pyproject.toml"
  - "uv.lock"
  - ".python-version"
---
# Python & uv Workspace Rules

## Toolchain
- Python **3.14**, pinned in `.python-version` (commit it). Never install Python manually; `uv` manages it.
- Packaging: `uv` with a mandatory lockfile (`uv.lock`, one for the whole workspace).
- Lint/format: Ruff, `line-length = 100`, `target-version = "py314"`, rules `E, F, I, B, UP`, double quotes, space indent.
- Tests: pytest. A smoke test per module prevents pytest exit code 5 (no tests collected) from breaking CI.

## Style
- Ruff is the single source of formatting: line length 100, rules `E, F, I, B, UP`, double quotes,
  space indent. `uv run ruff format .` decides layout — do not hand-align.
- Names: `snake_case` functions/vars, `PascalCase` classes, `UPPER_SNAKE` constants, `_leading` for
  internal. Public APIs carry type hints; boundaries use Pydantic models.
- Docstrings: module docstring first, then the LSFH header (STD-CODE-HEADER-001). English only.

## Root is virtual
The root `pyproject.toml` is orchestration-only (`uv init --no-package`). It holds dev tools
(`ruff`, `pytest`), `[tool.uv.workspace] members`, Ruff config and `testpaths`.

## Dependencies
- Add with `cd <module> && uv add <pkg>`, then `uv sync --all-packages` at the root. **Never `pip install`.**
- Dependencies live in the **module's** `pyproject.toml`, never in the root.
- Never edit `uv.lock` by hand. Run `uv lock --check` before committing dependency changes.
- Depending on another member: list it in `dependencies` and add `[tool.uv.sources] <pkg> = { workspace = true }`.
- Provider-specific dependencies never become mandatory for `core`; use optional connector plugins
  (`eodag`, `rio-cogeo`, `stac-validator`, `fsspec`, `adlfs`, `gcsfs`) only when a capability needs them.
- Install incrementally, as the milestone requires. Do not install the whole baseline at once.

## Baseline (STK-001 v2.0, Proposed)
| Capability | Technology |
|------------|-----------|
| Models / config | Pydantic + pydantic-settings |
| HTTP | httpx |
| Orchestration | Prefect (from M03) |
| Storage | Lattinus SDK (never boto3/MinIO directly) |
| EO / STAC | pystac, pystac-client |
| Geodata | rasterio, pyproj, shapely, pyogrio (only where validation requires) |
| Resilience | tenacity |
| Observability | OpenTelemetry + Prometheus |
| CLI / API | Typer / FastAPI (only interfaces actually exposed) |

**Deliberately excluded from the Ingestion baseline:** dask, xarray, apache-sedona, duckdb, polars,
scipy, pytorch, tensorflow, stackstac, odc-stac. They belong to transformation or later capabilities.

## Lock coupling warning
All members resolve together. Two modules needing incompatible versions of one library block the
**entire** workspace. If that happens, raise an RFC; the fallback boundary is a separate repository.

## Layout of a member
```
<dir>/src/<package>/   <dir>/tests/   <dir>/pyproject.toml (hatchling, packages = ["src/<package>"])
```
Create each internal folder only when the first code of that responsibility exists — not before.
