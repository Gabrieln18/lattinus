---
name: ddia-derived-pipelines
description: Batch, stream, CDC, derived data and end-to-end correctness (DDIA 2nd ed., ch. 11-13). Use when designing ingestion, transformation, the medallion layers, reprocessing, backfill, brokers, events, temporal joins, views, indexes or publishing results.
---
# Pipelines and derived data

## Ch. 11: Batch
- The Unix philosophy: immutable inputs, composable stages, new output. It lets you repeat and debug.
- Disk-based sorting beats in-memory aggregation when the data does not fit.
- Storage (distributed filesystem, object store) + orchestration (scheduling, allocation, retry).
- MapReduce is the conceptual base; dataflow engines reduce intermediate I/O. **Shuffle** is the
  expensive step. Joins: sort-merge, broadcast hash, partitioned hash. Handle hot keys (skew).
- Uses: ETL, analytics, ML data prep, DataFrames and publishing derived data. Do not write record by
  record into the production database from the job; publish in bulk and swap atomically.

## Ch. 12: Stream
- Traditional brokers (ack and remove) vs **log-based** (partitions, offsets, replay; order only within
  a partition). Slow consumers need dropping, buffering or backpressure.
- **Dual write** diverges. Prefer CDC or a log as the source. A transactional outbox is a common way to
  do this.
- Immutability gives audit and reconstruction; it costs retention and deletion.
- **Event time vs processing time**. Windows: fixed, hopping, sliding, session. Define what to do with
  late data.
- Joins: stream-stream, stream-table, table-table; the state changes over time.
- Fault tolerance: microbatch, checkpoint, transaction, idempotency.

## Ch. 13: The philosophy of streaming
- Integrate specialized tools by deriving data from one ordered stream, not by coordinating parallel
  writes.
- "Unbundling the database": indexes, caches and views are derivations you compose.
- **The end-to-end argument**: guarantees from TCP or the database do not prevent a duplicate created
  by the client; the operation ID must cross the whole path.
- Separate **timeliness** (see it updated) from **integrity** (no loss, no corruption). A delay is
  recoverable; corruption is not.
- Not every constraint needs synchronous coordination; sometimes compensating later is acceptable.
- Trust, but verify: audits, checksums, reconciliation.

## Checklist
Is the input immutable and retained? Is the output versioned? Does running twice give the same effect?
How do you backfill without affecting the online path? Where do invalid records go? How do you
reconcile?

## In Lattinus [Inference]
- Bronze immutable; Silver and Gold rebuildable, identifying inputs, code, parameters and model.
- Two-phase logical commit: write objects to a new prefix, then publish a manifest/pointer.
- A periodic reconciler between Storage, Data Management and Catalog.
- Scenes per pass call for batch; sensors and alerts may call for stream. Decide by the deadline, not
  the tool.
