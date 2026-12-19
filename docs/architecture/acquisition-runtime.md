# Acquisition Runtime — Decision Record

- **Scope:** Data Ingestion · the operational cycle between the connector seam and persistence
- **Status:** Approved (M03 · Acquisition Runtime)
- **Context:** M03 turns the connector seam built in M02 into a running acquisition cycle —
  discovery, transfer, staging, retry/backoff, rate limiting, checksum and idempotency — and is
  where Prefect enters the stack.

This record is the single source of truth for the decisions below. Where an architecture document
diverges, this record prevails until that document is updated.

## Decisions

### D1 — Runtime stays framework-agnostic; orchestration is the only Prefect boundary
The cycle is plain Python in `runtime/`. Prefect lives exclusively under `orchestration/prefect/`
and merely composes the runtime's steps — it does not reimplement them. The import direction
(`runtime -> core`; `orchestration -> core, runtime`) is enforced by the AST test, and
`tests/test_runtime_boundary.py` fails the build if any `prefect` import appears under `runtime/`.
This keeps the Runtime/Orchestration separation reviewable after M06.

### D2 — Retry/backoff is a runtime policy over the connector's typed errors
The adapter raises `DiscoveryError`/`TransferError` and performs no retry (connector contract D7).
`runtime/retry.py` wraps provider operations in bounded exponential backoff with jitter and retries
only those two errors — an `AuthenticationError` is deterministic and is never retried. Prefect
tasks add no second retry layer, so there is exactly one retry policy.

### D3 — The runtime composes the full acquisition record
`DiscoveredAsset` is pre-staging (no checksum, size, state, `run_id` or `correlation_id`).
`AcquisitionRuntime` attaches those fields after staging, producing the complete
`AcquisitionMetadata` with `state = STAGED`. The composition is the runtime's job (connector
contract D3).

### D4 — Staging layout is run-scoped, one directory per asset
`RunContext` anchors a run's staging root and mints its `run_id`/`correlation_id`. `StagingArea`
maps each asset to `<root>/<asset_id>/` with a sanitized filename. Staging is local and knows
nothing about storage — the physical layout of Bronze belongs to the Storage SDK (M05).

### D5 — Idempotency at M03 is identity reuse plus staging dedup
The connector already produces the deterministic `idempotency_key`/`asset_id`; the runtime reuses
them, and a re-run against the same staging area re-uses the staged bytes instead of re-downloading
(`deduplicated = True`). Persistence-level idempotency — one asset per key in Bronze — arrives with
the Storage SDK at M05.

### D6 — Rate limiting is per provider
`RateLimiter` enforces a minimum interval between calls to one key (the provider), shared across
the run, so retries and multi-asset downloads pace their provider calls.

### D7 — Observability is minimal and framework-light
The cycle emits structured events (`discovery.completed`, `asset.staged`) through `structlog`, the
baseline logging choice. Full OpenTelemetry/Prometheus wiring is deferred to M06 — M03 only needs
its cycle observable.

## Consequences for later milestones

- **M04 (Quality Gate):** insert the `ValidatorProtocol` between staging and persistence; the
  runtime already holds the staged path and checksum the gate needs.
- **M05 (Storage):** persist through `StoragePortProtocol` using the composed `AcquisitionMetadata`;
  the runtime must not reach storage directly.
- **M06 (Pipeline):** register the Prefect deployment (`orchestration/prefect/deployments.py` is a
  stub) and add the real observability exporters.

## Affected files

- `ingestion/src/lattinus_ingestion/runtime/` — `context`, `staging`, `retry`, `ratelimit`,
  `acquisition`
- `ingestion/src/lattinus_ingestion/orchestration/prefect/` — `tasks`, `flows`, `deployments`
- `ingestion/tests/` — runtime unit, contract and boundary tests; Prefect flow test
