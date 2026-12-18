## Objective
<!-- What changes and why. -->

## Linked
- Issue: #
- Milestone: M0X
- ADR / RFC: <!-- required for architectural changes -->

## Tests run
- [ ] `uv run ruff check .`
- [ ] `uv run ruff format --check .`
- [ ] `uv run pytest`
- [ ] `uv lock --check` (if dependencies changed)

## Boundary / docs impact
- [ ] Persistence goes through the Lattinus SDK only (no boto3 / MinIO / S3)
- [ ] No architectural rule added in code (ADR/RFC first)
- [ ] No secrets, `.env` contents or tokens in the diff or logs
- [ ] Docs / rules updated in the same PR if a decision changed
