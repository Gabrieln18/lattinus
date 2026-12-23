# Custom Provider — Decision Record

- **Scope:** Data Ingestion · the pluggable connector contract between the platform and third-party providers
- **Status:** Approved (M07 · Custom Provider Plugável)
- **Context:** a developer must be able to add a provider — beyond the native connectors — without editing
  the core. The pluggable component is `CustomProvider`: it reuses the `BaseConnector` contract and the
  `eodag` framework, and is discovered through Python entry points. References: ARQ-001 §2/§6/§7,
  STK-001 §3.2/§5, DEV-001 §3/§3.1, and this repo's `connector-contract.md`.

This record is the single source of truth for the decisions below. Where an architecture document
diverges, this record prevails until that document is updated.

## Decisions

### D1 — A pluggable connector is a `CustomProvider` subclass on the same seam
The contract is the existing connector seam, not a new one: `core/protocols.py::ConnectorProtocol` is the
structural contract, `connectors/base.py::BaseConnector` the abstract implementation, and
`connectors/custom/provider.py::CustomProvider` the base a plugin subclasses. A third-party connector is
indistinguishable from a native one to the runtime — it satisfies the same five operations and is driven
the same way. No policy of the runtime (retry, rate limit, staging, quality gate, persistence) is
duplicated in the plugin.

### D2 — The generic EODAG mechanics are shared, not re-implemented
`connectors/eodag.py::EodagConnector` owns the invariant mechanics of any EODAG-backed provider:
configure the client, translate discovery filters, map hits to the canonical vocabulary, fetch the bytes
and answer the health check. Both the native `Sentinel2Connector` and `CustomProvider` extend it, so a
plugin supplies only its identity, capabilities and EODAG mapping — never plumbing. `eodag` is imported
lazily inside `_build_gateway`, so importing a connector module never requires the optional plugin.

### D3 — Registration and discovery are by entry points (group `lattinus.connectors`)
`connectors/registry.py::ConnectorRegistry` resolves a connector name to its `BaseConnector` subclass.
Native and third-party connectors are discovered the same way — through
`importlib.metadata.entry_points(group="lattinus.connectors")` — so a plugin distributed by another
package is picked up without editing the core. Discovery enumerates names **without importing plugin
code**; a plugin is imported only when it is loaded for a specific connector, so a broken or uninstalled
plugin never blocks the registry. Explicit `register()` is supported for tests and embedding, and
overrides a same-named entry point. An unknown name raises `ConnectorNotFoundError`.

### D4 — Provider identity stays the closed, catalogued enum
A plugin declares its `provider` as an **existing** `Provider` member (`core/models/enums.py`), the same
closed `StrEnum` that mirrors the orbital-platform catalog. A genuinely new platform enters the enum by
the catalog-driven, additive, reviewed route — never by widening `Provider` to a free `str` at runtime.
This preserves the deterministic identity (`COD-001`/`D9` of the connector contract) and keeps every
model that carries a provider — `ProviderCapabilities`, `DiscoveryItem`/`DiscoveredAsset`,
`PersistRequest`, the persisted event — unchanged.

### D5 — `eodag` and its capability plugins stay optional, out of the core baseline
The pluggable connector introduces **no mandatory core dependency**. `eodag` and the connector capability
plugins (`rio-cogeo`, `stac-validator`, `fsspec`, `adlfs`, `gcsfs`) remain optional plugins declared in
the **member** extra `[project.optional-dependencies].connectors` (`STK-001 §3.2`), installed per
capability/provider. The CI boundary guard (plugins confined to `connectors/`, plus the `boto3`/`minio`
guard) is unchanged. The registry itself uses only the standard library (`importlib.metadata`).

### D6 — The registry lives in `connectors/`, not `catalog/registry/`
`ARQ-001 §5` lists `catalog/registry/` for the platform's **Metadata Catalog** indexing — a different
concern. Placing the connector registry here keeps the import matrix acyclic: `connectors -> core` and
`runtime -> connectors` are allowed, whereas a registry under `catalog/` that imported connector classes
would violate `catalog -> core`.

## Consequences for later milestones

- **New platform:** regenerate the `Provider` enum from the PO catalog (the reviewed additive change),
  then ship a `CustomProvider` subclass + its entry-point registration.
- **M08/M09:** the registry is the seam a CLI/interface resolves connectors by name; no change to this
  boundary is expected.

## Affected files

- `ingestion/src/lattinus_ingestion/connectors/eodag.py` — shared `EodagConnector` + helpers + `EodagGateway`
- `ingestion/src/lattinus_ingestion/connectors/custom/` — `CustomProvider`, `CustomProviderSettings`
- `ingestion/src/lattinus_ingestion/connectors/registry.py` — `ConnectorRegistry` and entry-point discovery
- `ingestion/src/lattinus_ingestion/connectors/sentinel2/connector.py` — now extends `EodagConnector`
- `ingestion/src/lattinus_ingestion/core/errors.py` — `ConnectorNotFoundError`
- `ingestion/pyproject.toml` — connector plugin extra + `[project.entry-points."lattinus.connectors"]`
- `ingestion/tests/` — registry unit tests, custom-provider unit + contract tests, plugin smoke test
