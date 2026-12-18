---
name: ddia-storage-models
description: Data models, query languages, storage engines and indexes (DDIA 2nd ed., ch. 3-4). Use when modeling entities, choosing a database or format, indexing, optimizing queries, or working with PostGIS, Parquet, Iceberg, COG, Zarr, time series, text search or vector search.
---
# Models and storage

## Ch. 3: Data models
- **Relational**: joins and many-to-one / many-to-many relations.
- **Document**: the whole tree is read at once, locality, schema on read; suffers when relations grow.
- **Graph** (property graph/Cypher, triples/SPARQL, Datalog, recursive SQL CTE): when the connections
  are the object of the query.
- **Normalize** gives a single source and simple writes; **denormalize** speeds reads and creates
  derived data to maintain.
- **Star and snowflake**: facts and dimensions for analytics.
- **GraphQL**: the client chooses the shape of the response, with limits on what it may query.
- **Event sourcing and CQRS**: immutable events as the record, derived read views. Costs: versioning
  events, deterministic reprocessing, deleting personal data.
- **DataFrames, matrices and arrays**: the bridge between tabular data, ML and scientific data.

## Ch. 4: Storage and retrieval
- Every index speeds reads and charges on writes and space.
- **LSM**: log and memtable, sorted SSTables, compaction, Bloom filters. Good for writes; watch compaction.
- **B-tree**: pages updated in place, with a WAL. Predictable reads; the relational default.
- Compare write, read and space amplification against your load, by measuring.
- Secondary, clustered and covering indexes; in-memory databases.
- **Analytical**: columnar storage, compression, sorting, vectorized or compiled execution,
  materialized views and cubes. Cloud warehouses separate file format, table format, catalog and
  query engine.
- **Multidimensional indexes** (R-tree, space-filling curves): queries along several dimensions at
  once, such as latitude and longitude.
- **Full-text**: inverted index. **Vector**: semantic search by embeddings; exact index (flat) or
  approximate (IVF, HNSW), trading recall for speed.

## How to decide
List the real queries, the read/write ratio, selectivity, item size, relations and update pattern.
Only then choose the engine.

## In Lattinus [Inference]
- PostgreSQL for control state; object store for the bytes; a STAC catalog for discovery.
- Zarr chunking and COG tiles are an index decision: align them to access (a time series per plot vs
  a single-date map). The two patterns may need two materializations.
- Partition tables by time and region only if the filters use those columns; avoid many small files.
- Simple lineage fits tables and a recursive CTE; do not adopt a graph database without queries that
  require it.
- Embeddings (Clay/Prithvi) are derived: keep the model version to rebuild the index.
