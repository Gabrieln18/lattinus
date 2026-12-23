# Connector Contract — Decision Record

- **Scope:** Data Ingestion · the seam between the runtime and provider adapters
- **Status:** Approved (basis for M03 · Acquisition Runtime)
- **Context:** the first connector implementation (M02 · Sentinel-2) pinned, in code, contract
  decisions that previously existed only by implication in the architecture documents.

This record is the single source of truth for the decisions below. Where an architecture document
diverges, this record prevails until that document is updated.

## Decisions

### D1 — The connector seam
The five operations stand: `authenticate`, `discover`, `download`, `map_metadata`, `health_check`.
The role split is: `ConnectorProtocol` (in `core`) is the structural seam consumers depend on;
`BaseConnector` (in `connectors/`) is the abstract base implementation. One defines, the other
implements.

### D2 — Discovery type boundary
`discover` returns `list[DiscoveryItem]` (a typed hit, still in the provider's vocabulary);
`map_metadata` returns `DiscoveredAsset` (the canonical record, with deterministic identity
resolved). Neither carries raw `dict[str, Any]`.

### D3 — Where the full asset record is assembled
`DiscoveredAsset` is the **pre-staging** state: it holds no checksum, size, `state`, `run_id` or
`correlation_id`, because those values do not exist at discovery time. `AcquisitionMetadata` (the
full record) is composed later by the runtime + quality gate when the staging results are attached.
The runtime (M03) owns that composition.

### D4 — `capabilities` is part of the contract
`ProviderCapabilities` is exposed by the connector as part of the seam (previously required by the
documents but absent from the operation list). It lets the runtime/catalog inspect a provider
without importing the adapter or its external SDK.

### D5 — Adapter implementation pattern
`download()` is concrete in `BaseConnector`: it creates the staging directory, delegates the raw
transfer to `_fetch`, enforces the size limit and computes the checksum (SHA-256). A provider
adapter implements only the provider-specific behavior: `authenticate`, `discover`, `_fetch`,
`map_metadata`, `health_check`. Every new provider from M03 on follows this pattern.

### D6 — Connector dependency direction  *(policy decision)*
The connector depends on **`core` only** (+ standard library and optional plugins). It imports
neither `runtime`, `catalog` nor `storage_adapter`. The runtime drives the connector through the
seam, never the other way around; the import matrix stays acyclic (`connectors -> core`). This
decision supersedes the earlier wording that allowed the connector to depend on `runtime`.

### D7 — Errors and the retry boundary
The adapter raises the core taxonomy — `AuthenticationError`, `DiscoveryError`, `TransferError` (all
derived from `ConnectorError`) — and implements no retry. Retry/backoff and circuit-breaker policy
belong to the runtime (M03). The adapter must fail in a typed, auditable way.

### D8 — Credentials and configuration convention
Each connector has its own configuration with its own env prefix (e.g. `LATTINUS_SENTINEL2_*`).
Credentials come exclusively from the provider client's own env/secret manager (e.g. EODAG's native
configuration) — never in the Lattinus configuration, code, documents or logs. Signed URLs are
redacted in logs.

### D9 — Canonical provider name  *(policy decision)*
The canonical identifier is the `Provider` enum member (`SENTINEL2_MSI = "sentinel2_msi"`), as
already published. The short ingestion-scope name (`sentinel2`) remains only a **documentation
alias**, never an identity in code, routing or keys.

### D10 — Pluggable connectors via the same seam  *(M07 · policy decision)*
Native and third-party connectors share one contract and one discovery mechanism. A plugin subclasses
`connectors/custom/provider.py::CustomProvider` and registers through the `lattinus.connectors`
entry-point group, resolved by `connectors/registry.py::ConnectorRegistry` — without editing the core.
The generic `eodag` mechanics live in `connectors/eodag.py::EodagConnector` (the D5 pattern), so a
plugin supplies only its identity, capabilities and mapping. Provider identity stays the closed
`Provider` enum (D9); a new platform is an additive, catalog-driven enum change. `eodag` and the
connector capability plugins stay optional (STK-001 §3.2). Full rationale in `custom-provider.md`.

## Consequences for M03

- Build against `ConnectorProtocol`; do not redesign the seam.
- Drive the connector and **compose** `AcquisitionMetadata` (D3), attaching the staging fields.
- Implement retry/backoff over the adapter's typed errors (D7).
- Do not make the connector depend on the runtime (D6).

## Affected files

- `ingestion/src/lattinus_ingestion/core/protocols.py` — `ConnectorProtocol`
- `ingestion/src/lattinus_ingestion/core/models/{discovery,capabilities}.py`
- `ingestion/src/lattinus_ingestion/connectors/base.py`
- `ingestion/src/lattinus_ingestion/connectors/eodag.py` — `EodagConnector` (M07)
- `ingestion/src/lattinus_ingestion/connectors/custom/` — `CustomProvider` (M07)
- `ingestion/src/lattinus_ingestion/connectors/registry.py` — `ConnectorRegistry` (M07)
- `ingestion/src/lattinus_ingestion/connectors/sentinel2/`
