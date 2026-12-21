# Quality Gate — Decision Record

- **Scope:** Data Ingestion · the boundary gate between staging and persistence
- **Status:** Approved (M04 · Quality Gate)
- **Context:** M04 turns staging into a gate: a staged asset must prove its integrity, format,
  content and metadata consistency before it is fit to persist. A rejected asset goes to an
  auditable quarantine — no rejected byte reaches Bronze. Reference: ADR-003 (Staging, Quality
  Gate e Bronze).

This record is the single source of truth for the decisions below. Where an architecture document
diverges, this record prevails until that document is updated.

## Decisions

### D1 — The gate lives in `catalog/`, the operational registry of the acquisition
The implementation sits in `catalog/quality/`, not in `runtime/`. `catalog` is the internal registry
of the acquisition (validation, minimum identity/lineage), distinct from the platform's global
Metadata Catalog. The import direction (`catalog -> core`) keeps it a consumer of the vocabulary,
never of the runtime.

### D2 — One seam: `ValidatorProtocol.validate(staged artifact)`
The gate reads content, so the contract carries the artifact, not just the metadata. The core
protocol is `ValidatorProtocol.validate(artifact: StagedArtifact) -> ValidationReport`; the input is
the core value object `StagedArtifact{metadata, staging_path, checksum}`. This is a contract-shape
change (previous signature was `validate(metadata, checksum)`), decided here per the change workflow.

### D3 — Checks are pure functions; the gate only sequences them
`catalog/quality/checks.py` holds one pure function per minimum gate — `check_checksum`,
`check_format`, `check_minimal_metadata`, `check_cloud_cover`, `check_size_limits`. Each takes the
artifact (plus explicit limits) and returns a single immutable `QualityCheckResult`; none has
hidden state or provider knowledge. `QualityGateValidator` runs them in a fixed order and assembles
the `ValidationReport`, whose `passed`/`retryable` are derived (from `core`).

### D4 — Content-level knowledge is delegated to an injected inspector
The required-bands/variables gate cannot be read without knowing the asset's internal layout, so it
is delegated to a `ContentInspector` supplied with the connector/format. Two concrete inspectors
ship with M04: `RasterBandInspector` reads the band count from a (Geo)TIFF/COG header (parses the
TIFF IFD directly — no raster dependency) and `Sentinel2BandInspector` presets the expectation to
the Sentinel-2 L2A band set (13). Content the reader cannot probe (HDF5, NetCDF, SLC) reports the
gate as `SKIPPED` (a warn, never a fake pass) — the format-specific strategy ADR-003 §4 anticipates.

### D5 — Failure semantics: retryable → `RETRYING`, else `QUARANTINED`
A retryable failure (missing or corrupt bytes → re-acquire) moves the asset to `RETRYING`; a
definitive or invalid failure (bad format, missing metadata, out-of-range size/cloud cover) moves it
to `QUARANTINED`. A passed report moves it to `VALIDATED`. The transition is asserted against the
state machine, so an illegal move raises rather than silently advancing.

### D6 — Quarantine is auditable and retained
`QuarantineStore` writes one directory per rejected asset holding the retained payload (when still
present) and a `report.json` with a `QuarantineRecord` (reason, full report, checksum, provider
identity, `retained_at`). Retention is defined and explicit: the payload and report stay on disk
until a human reviews the quarantine directory.

### D7 — Wiring is opt-in; the runtime stays usable for staging alone
`AcquisitionRuntime` accepts an optional `validator` and `quarantine`. When a validator is injected,
`acquire()` validates each staged asset (after `stage()`); when none is, the cycle stops at `STAGED`
as before. This keeps discovery probes and low-level tests untouched and makes the gate a clearly
injected dependency.

### D8 — Limits are configuration, not constants
Size limits, the accepted-format set and the cloud-cover ceiling live in `Settings`
(`LATTINUS_INGESTION_*`): `min_asset_size_bytes`, `max_asset_size_bytes`, `accepted_formats`
(empty = accept any), `max_cloud_cover_pct` (None = no ceiling), `quarantine_dir`.

## Consequences for later milestones

- **M05 (Storage):** only a `VALIDATED` asset may be persisted; the gate's `ValidationReport` is
  already part of `PersistRequest.quality_report`.
- **M06 (Pipeline):** extend the content inspectors beyond band count (resolution, nodata, CRS-based
  gates) and add the observability exporters.

## Affected files

- `ingestion/src/lattinus_ingestion/core/hashing.py` — shared SHA-256 primitive (staging + gate)
- `ingestion/src/lattinus_ingestion/core/models/artifact.py` — `StagedArtifact`
- `ingestion/src/lattinus_ingestion/core/protocols.py` — `ValidatorProtocol` signature
- `ingestion/src/lattinus_ingestion/catalog/quality/` — `checks`, `validator`, `inspectors`, `quarantine`
- `ingestion/src/lattinus_ingestion/runtime/acquisition.py` — `validate()` + `acquire()` wiring
- `ingestion/tests/` — gate unit tests, format-inspector tests, runtime validation tests,
  integration cycle test, validator contract test
