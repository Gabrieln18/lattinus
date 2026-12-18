---
name: ddia-replication-sharding
description: Replication, offline/local-first synchronization and partitioning (DDIA 2nd ed., ch. 6-7). Use when dealing with replicas, failover, multi-region, an edge that syncs, conflicts, partition key, hot spots, multi-tenancy or rebalancing.
---
# Replication and sharding

## Ch. 6: Replication
Replication is not backup: deletions and corruption propagate too.
- **Single leader**: synchronous (durable, blocking) vs asynchronous (fast, may lose writes on
  failover). A new follower: snapshot plus a position in the log. Failover risks a badly tuned timeout
  and split brain.
- Logs: by statement, WAL shipping or logical (row); logical eases different versions and CDC.
- **Replication lag**: if the product needs it, guarantee read-your-writes, monotonic reads and
  consistent prefix.
- **Multi-leader**: several regions and offline clients. **Sync engines and local-first**: every device
  is a replica. Conflicts: avoid, last-write-wins (loses data), merge manually, CRDT or operational
  transformation. Converging does not guarantee a business rule is respected.
- **Leaderless**: quorums w + r > n, read repair, hinted handoff, anti-entropy. A quorum alone does not
  guarantee linearizability.
- Concurrent writes: happens-before relation and version vectors.

## Ch. 7: Sharding
- Partition only when one node is not enough: it brings routing, cross-shard queries and distributed
  transactions.
- **By range**: good for intervals; risk of a hot spot (sequential time). **By hash**: distributes,
  loses order. Do not use hash modulo the number of nodes.
- Hot keys may need their own treatment.
- Automatic rebalancing helps but can worsen an overload; keep human control.
- **Local secondary index**: simple writes, scatter/gather reads. **Global**: targeted reads, writes
  touch several shards.
- Sharding by tenant isolates clients, but large tenants imbalance.

## In Lattinus [Inference]
- Candidate keys: spatial cell + time window, or tenant. Validate against the real distribution of
  AOIs; the harvest season creates seasonality.
- Geometries that cross cells need a rule (duplicate or query neighbours).
- Edge: sensor observations as immutable facts with a unique ID avoid most conflicts. Configuration
  and firmware need a clear owner.
- Object storage already replicates bytes; still plan backup, versioning and accidental deletion.
