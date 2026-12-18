---
name: ddia-transactions-consistency
description: Transactions, isolation, distributed failures, linearizability and consensus (DDIA 2nd ed., ch. 8-10). Use for concurrency, retries, idempotency, job queues, locks, leases, version publication, timestamps, IDs, leader election or "exactly-once".
---
# Transactions and consistency

## Ch. 8: Transactions
- ACID: atomicity (abort everything), consistency (application invariants), isolation, durability
  (never absolute).
- **Read committed**: no dirty read or write. **Snapshot isolation/MVCC**: a consistent view; names
  vary between databases, check yours.
- **Lost update**: atomic operation, `SELECT FOR UPDATE`, compare-and-set or automatic detection.
- **Write skew and phantoms**: a decision based on a read that another transaction invalidates.
  Requires serializable, appropriate locks or a constraint.
- **Serializable**: serial execution (short transactions), 2PL (locking and deadlock), SSI (optimistic;
  redo aborts).
- **2PC** gives atomic commit, but can stall if the coordinator dies. Across different systems (XA) the
  operational cost is high.
- Process a message exactly once in effect: record the ID together with the result, in the same
  transaction.

## Ch. 9: Distributed systems problems
- Partial failures. With no response, you do not know whether the operation happened.
- A timeout is a choice between detecting late and accusing wrongly.
- A wall clock jumps and drifts: do not use it to order causality; use a monotonic clock for durations.
- Processes pause. A node cannot know on its own whether it still holds a lease: the protected
  resource must validate a **fencing token**.
- Byzantine faults are usually out of scope for a self-owned datacenter.
- Declare the system model; separate safety (the bad thing never happens) from liveness (a good thing
  happens).
- Formal methods, randomized tests, fault injection and deterministic simulation find what ordinary
  tests do not.

## Ch. 10: Consistency and consensus
- **Linearizability**: behaves like a single copy, with a recency guarantee. Useful for leader
  election, uniqueness and coordination between channels. Costs latency and, under a partition,
  availability.
- **IDs and logical clocks**: Lamport and hybrid clocks order causally, but are not enough to guarantee
  uniqueness of a value at the moment of decision.
- **Consensus** (Paxos, Raft and the like) is equivalent to problems like CAS, a shared log and atomic
  commit. It needs a majority. Use a ready service (ZooKeeper, etcd) or your database's guarantees; do
  not implement it.

## In Lattinus [Inference]
- Publishing a version: a transaction with `UNIQUE(dataset, version)` and
  `UPDATE ... WHERE state = 'VALIDATED'`, checking rows affected.
- The idempotency key derives from provider + product ID + processing version, not from the clock.
- Separate acquisition, ingestion and processing times, all in UTC.
