# Storage Integration — Decision Record

- **Scope:** Data Ingestion · the persistence boundary between the quality gate and Bronze
- **Status:** Approved (M05 · Storage Integration)
- **Context:** M05 closes the acquisition cycle: a `VALIDATED` asset is persisted in Bronze
  exclusively through the Lattinus Storage SDK contract (`persist_bronze`), never through a direct
  bucket client. The Ingestion layer does not access S3/MinIO, does not define the physical layout
  and does not use `boto3`. Reference: ADR-001 (Ingestion accesses Storage via SDK), IF-001 (the
  operation contract), EVT-001 (`asset.bronze.persisted`).

This record is the single source of truth for the decisions below. Where an architecture document
diverges, this record prevails until that document is updated.

## Decisions

### D1 — Persistence goes through the seam, never the backend
The Ingestion layer depends only on `core/protocols.py::StoragePortProtocol.persist_bronze`. The
implementation lives in `storage_adapter/` (import direction `storage_adapter -> core`), so the
runtime and every other consumer are bound to the contract, not to a bucket client. This is the
concrete reading of ADR-001: bucket, layout, URI, versioning and retention stay the storage's
concern; the caller passes a `PersistRequest` and receives an opaque `PersistResult`.

### D2 — A reference adapter stands in for the SDK until it exists
The Lattinus SDK is not yet wired. Rather than a temporary direct MinIO access — which ADR-001
explicitly forbids — M05 ships `storage_adapter/local.py::LocalStorageAdapter`, a pure-Python
reference implementation of the contract that persists into a local Bronze root. It reproduces the
contract's guarantees offline (idempotency, atomic write, opaque URI, event emission), so the
runtime, the tests and the contract gate run today, and the real SDK drops in later behind the very
same Protocol. The M05 card authorizes exactly this ("use um adapter de teste").

### D3 — Idempotency is one asset per `idempotency_key`
`persist_bronze` is keyed by `request.idempotency_key`: the adapter maps the key to one Bronze
directory and writes a `result.json` commit marker. A repeat call returns the stored result flagged
`deduplicated = True` instead of re-persisting. This is where persistence-level idempotency (ADR-002)
is realized — the runtime reused the key from identity; the storage enforces it.

### D4 — The write is atomic from the consumer's point of view
The payload is copied to a temporary file and renamed into place (`os.replace`), and the
`result.json` commit marker is written last, so a partial write is never visible and a crash
mid-write is simply retried. A failed write publishes no event — matching IF-001 §4 ("falha parcial
não publica evento").

### D5 — The Bronze event is emitted only after a successful write
`LocalStorageAdapter` builds `AssetBronzePersistedEvent` (EVT-001) once the bytes are in place and
returns its `event_id` in the `PersistResult`; the event payload is persisted alongside
(`event.json`). A rejection or an error leaves no event.

### D6 — Errors map to states; retryability is derived
The adapter returns `PersistResult.fail(error_code=...)` with the IF-001 §5 code (a missing content
reference is `INVALID_REQUEST`; an I/O failure is `UNAVAILABLE`); `PersistResult.retryable` derives
from `RETRYABLE_STORAGE_ERRORS`. The runtime maps the outcome onto the state machine:
success → `PERSISTED`, retryable failure → `RETRYING`, definitive failure → `FAILED`. The transition
is asserted against the state machine, so an illegal move raises.

### D7 — Wiring is opt-in; only a `VALIDATED` asset reaches Bronze
`AcquisitionRuntime` accepts an optional `storage`. When both a `validator` and a `storage` are
injected, `acquire()` persists each asset that passed the gate (after `validate()`); when either is
absent, the cycle stops earlier as before. `persist()` itself refuses any asset not in `VALIDATED`,
so a rejected or unvalidated asset can never reach Bronze. This mirrors the gate's own opt-in
wiring (M04 D7).

### D8 — The Bronze root is configuration
The reference adapter's root lives in `Settings` (`LATTINUS_INGESTION_STORAGE_ROOT`,
`storage_root`). The tier is always `bronze`; the physical layout is the adapter's, not the caller's,
so it is never exposed through configuration.

## Consequences for later milestones

- **M06 (Pipeline):** the real Lattinus SDK replaces `LocalStorageAdapter` behind
  `StoragePortProtocol`; publication (`PERSISTED → PUBLISHED`) and the observability exporters
  arrive with the pipeline.
- **M07 (Custom Provider) / M08:** no change to this boundary; further providers reuse the same
  seam.

## Affected files

- `ingestion/src/lattinus_ingestion/storage_adapter/` — `__init__`, `local` (the reference adapter)
- `ingestion/src/lattinus_ingestion/core/protocols.py` — `StoragePortProtocol` is now
  `@runtime_checkable`
- `ingestion/src/lattinus_ingestion/core/config.py` — `storage_root`
- `ingestion/src/lattinus_ingestion/runtime/acquisition.py` — `storage` injection, `persist()`,
  `acquire()` wiring
- `ingestion/tests/` — adapter unit tests, runtime persistence tests, integration cycle through
  Bronze, storage-port contract test
