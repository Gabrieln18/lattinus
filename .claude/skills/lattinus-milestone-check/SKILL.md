---
name: lattinus-milestone-check
description: Assess Data Ingestion milestone status (M00–M06) against acceptance criteria and report what is done, missing, or blocked. Use when the user asks about progress, "are we done with M0X", what to do next, or before closing a milestone or opening a PR.
---

# Milestone check

Acceptance criteria (the delivery must **work**, not just have tasks ticked):

| M | Check |
|---|-------|
| M00 | `uv sync --all-packages` ok; `import lattinus_ingestion` ok; ruff + pytest green; `.python-version` committed |
| M01 | models, contracts, exceptions, config, identity, state exist; no provider imports in `core` |
| M02 | Sentinel-2 `BaseConnector`: authenticate, discover, download, map_metadata, health_check; nothing Sentinel-specific in `core` |
| M03 | full acquisition flow: discovery, transfer, staging, retry/backoff, rate limit, checksum, idempotency; Prefect used |
| M04 | quality gate checks + auditable quarantine |
| M05 | persistence to Bronze only via SDK (or test adapter); no boto3 |
| M06 | one Sentinel-2 product: discovered → acquired → validated → deterministic ID → persisted → retrievable; tested and documented |

Procedure: inspect repo, run the check commands, then report per milestone as ✅ / ⚠️ / ❌ with evidence
(file paths, command output). Recommend the single next action. After M06, trigger the doc review listed in
`rules/04-documentation-standard.md`.
