---
name: lattinus-connector
description: Scaffold or review a provider connector for Lattinus Data Ingestion (Sentinel-2 first). Use when implementing M02, adding a new EO provider, or when the user mentions connector, provider adapter, STAC, discovery, or download in the ingestion module.
---

# Provider connector

Location: `ingestion/src/lattinus_ingestion/connectors/<provider>/`.

Implement the connector contract (`ConnectorProtocol` in `core/protocols.py` today; `BaseConnector`
delivery is open at M01.1):
```python
class BaseConnector(Protocol):
    def authenticate(self) -> None: ...
    def discover(self, request: "AcquisitionRequest") -> list["ProviderAsset"]: ...
    def download(self, asset: "ProviderAsset", dest: "Path") -> "Path": ...
    def map_metadata(self, asset: "ProviderAsset") -> "AssetMetadata": ...
    def health_check(self) -> bool: ...
```
Rules:
- Provider specifics (STAC collection ids, band names, auth flow) stay inside the connector package.
- Config and credentials via `pydantic-settings`; never log secrets.
- HTTP via `httpx`; retries via `tenacity` (from M03); STAC via `pystac-client`.
- Add provider-only dependencies to `ingestion/pyproject.toml` with `uv add`, not to the root.
- Tests: contract tests against `BaseConnector` + recorded fixtures; no live network in unit tests.
- Reference: DEV-001. Do not touch `core` for provider needs; if `core` is insufficient, open an RFC.

**Done when:** the connector implements every `BaseConnector` method, contract tests pass offline
(no live network), and `uv run ruff check .` + `uv run pytest` are green. Attach the real output.
