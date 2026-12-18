# Git, Commits & CI

## Commits (Conventional Commits)
`feat:`, `fix:`, `docs:`, `chore:`, `refactor:`, `test:`, `ci:` — imperative, English, ≤ 72 chars subject.
Optional scope = module, e.g. `feat(ingestion): add deterministic asset identity`.
Body lists what changed and why when non-trivial.

## Before committing
`git status` — expected tracked files include `.gitignore`, `.python-version`, `pyproject.toml`, `uv.lock`,
module folders. `.venv/` must never appear.

## Branches & PRs
- Branch names: `feature/<slug>`, `fix/<slug>`, `docs/<slug>`.
- PR description: objective, linked issue, milestone, tests run, docs/ADR impact.
- Architectural changes require an ADR/RFC linked in the PR.

## CI (GitHub Actions)
CI runs: `uv sync --all-packages`, `ruff check`, `ruff format --check`, `pytest`, `uv lock --check`.
Keep local checks identical to CI. Issue templates: `config.yml`, `bug_report.yml`, `feature_request.md`.

## Note on CONTRIBUTING.md
The Notion CONTRIBUTING template is generic (npm/pip examples). For this repo the authoritative workflow
is `uv`-based; update CONTRIBUTING.md accordingly.
