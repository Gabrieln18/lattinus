---
paths:
  - "ingestion/**"
  - "transformation/**"
  - "sdk/**"
---
# Data-intensive architecture rules

Durable guarantees for any code that stores, derives or publishes data. The rationale lives in the
`ddia-*` skills (`.claude/skills/`); this file is the enforced minimum. [Book, ch. N] marks a guarantee
taken from DDIA.

## Identity and idempotency
1. The same input yields the same identity; rerunning any job has the same effect (idempotency).
2. The idempotency key derives from source (provider) + product ID + processing version — **never**
   from a timestamp or a random value.
3. A remote call is not a local function: it carries a timeout and is idempotent; a retry without
   backoff is forbidden.

## Single source of truth — no dual write
4. Storage and the Data Management / Catalog registration are never two independent writes. Use a
   two-phase logical commit (write objects to a new prefix, then publish a manifest / pointer) or a
   transactional outbox. [Book, ch. 12-13]
5. Bronze is immutable. Silver and Gold are derived and must be rebuildable, naming their inputs, code,
   parameters and model version. [Book, ch. 1, 11]
6. No module reads another module's database or internal storage.

## Publication and consistency
7. Publishing a version is a single transaction: `UNIQUE(dataset, version)` plus
   `UPDATE ... WHERE state = 'VALIDATED'`, with rows affected checked. Concurrent publication must not
   create a duplicate version or an invalid state transition. [Book, ch. 8]
8. Acquisition, ingestion and processing times are separate and in UTC. A wall clock is never used to
   order causality. [Book, ch. 9]

## Contracts
9. Every dataset, interface and event carries a version and a written compatibility rule. Units, CRS,
   axis order, nodata, scale/offset and timezone are part of the contract — not optional metadata.
   [Book, ch. 5]

## Reconciliation and failure
10. A periodic reconciler or check runs between Storage, Data Management and Catalog; invalid records
    go to an auditable quarantine — never silently dropped.
11. Separate timeliness from integrity: a delay is recoverable, corruption is not. Prefer re-deriving
    over patching in place.

## Responsibility
12. Every alert carries `confidence_score`, `model_version` and the data date. Plan deletion (e.g. keys
    per data subject) before writing personal data to immutable storage. [Book, ch. 14]

Mechanical check: the `reviewer` DDIA checklist (`.claude/agents/reviewer.md`); boundary hooks under
`.claude/hooks/`.
