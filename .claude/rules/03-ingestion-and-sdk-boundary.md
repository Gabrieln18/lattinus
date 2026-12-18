---
paths:
  - "ingestion/**"
  - "sdk/**"
---
# Ingestion & SDK Boundary (ADR-001 / IF-001)

## Ingestion internal layout (`ingestion/src/lattinus_ingestion/`)
```
core/               contracts, types, identity, config, errors (provider-agnostic)
connectors/         one adapter per provider
runtime/            discovery, transfer, staging, jobs
catalog/            operational acquisition metadata, validation, minimal lineage
storage_adapter/    translates domain objects to the Storage SDK contract
orchestration/prefect/   flows, tasks, deployments
interfaces/         CLI, API, health checks
```

## Mandatory rules
1. **No provider specifics in `core`.** Sentinel-2 particularities stay in `connectors/`.
2. **Storage only through the Lattinus SDK.** The Ingestion module never imports `boto3`, never touches
   S3/MinIO, and never defines physical layout. If the SDK lacks the Storage contract, use a **test adapter**.
   Do not create temporary direct MinIO access ("no shortcut").
3. **Connector contract:** `ConnectorProtocol` (`core/protocols.py`) is the contract today. Whether a
   reusable `BaseConnector` abstract base is also delivered is open (M01.1) — do not decide it in code.
4. **Deterministic identity and idempotency:** the same input yields the same asset identity; reruns are safe.
5. **Quality Gate before persistence:** integrity, expected files, checksum, mandatory metadata, identity,
   metadata↔product consistency. Invalid assets go to an **auditable quarantine**.
6. **Runtime vs Orchestration are separate:** runtime holds the logic; Prefect flows only orchestrate it.
7. **Credentials** come from env/vault/secret manager through `pydantic-settings`; never in code, logs, tests, docs.
8. Prefect enters at M03, not earlier.

Mechanical check: `.claude/hooks/boundary_audit.py` and the `reviewer` subagent (`/boundary-audit`).
