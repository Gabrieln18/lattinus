# Contributing to Lattinus

This repo is a **Python monorepo (uv workspace)** that grows one milestone at a time. The authoritative
workflow is `uv`-based — ignore generic npm/pip templates.

## Setup

```
uv python install 3.14
uv sync --all-packages      # plain `uv sync` does NOT install workspace members
```

## Daily commands

| Need | Command |
|------|---------|
| Sync everything | `uv sync --all-packages` |
| Add a dependency to a module | `cd <module> && uv add <pkg>` then `uv sync --all-packages` at root |
| Lint / format | `uv run ruff check .` / `uv run ruff format .` |
| Test all / one module | `uv run pytest` / `uv run --package lattinus-ingestion pytest` |
| Lock consistency | `uv lock --check` |

## Hard rules

1. Never `pip install`. Never hand-edit `uv.lock`. Dependencies go in the **module's** `pyproject.toml`.
2. Persistence only through the **Lattinus SDK** (no `boto3`, no direct MinIO/S3).
3. Provider-specific logic never enters `ingestion/core`.
4. No architectural rule hidden in code: new rule → ADR/RFC first.
5. Credentials from env/vault/secret manager only — never in code, logs, docs or commits.
6. Conventional Commits, imperative, English, ≤ 72 chars subject.

## Commits & PRs

- Branch names: `feature/<slug>`, `fix/<slug>`, `docs/<slug>`.
- PRs: objective, linked issue, milestone, tests run, ADR link if architectural.
- Keep local checks identical to CI (see `integrations/github-and-ci.md`).
