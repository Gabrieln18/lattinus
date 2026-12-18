# GitHub & CI

The repo-meta files live at the repository root (`.github/**`, `CHANGELOG.md`, `CONTRIBUTING.md`,
`CODE_OF_CONDUCT.md`, `.gitignore`, `.env.example`). Ready-to-copy versions are in `templates/` —
do not hand-write them again.

- CI job (`.github/workflows/ci.yml`): install uv → `uv sync --all-packages` → `ruff check` →
  `ruff format --check` → `uv lock --check` → `pytest`.
- Smoke tests prevent pytest exit code 5 (no tests collected) from failing CI.
- Issue templates: `config.yml`, `bug_report.yml`, `feature_request.md`. PR checklist:
  `.github/pull_request_template.md`.
- PRs: Conventional Commit title, linked issue, milestone, ADR link if architectural.
- Secrets only via repository secrets; never echo them.

## Keeping local == CI

Run the exact CI steps before opening a PR:

```
uv sync --all-packages
uv run ruff check .
uv run ruff format --check .
uv lock --check
uv run pytest
```

## Prefect (from M03)

Flows live in `ingestion/src/lattinus_ingestion/orchestration/prefect/`. Flows orchestrate runtime
logic; they do not contain it. No Prefect code lands before M03.
