---
name: ddia-tradeoffs-requirements
description: Architecture trade-offs and non-functional requirements (DDIA 2nd ed., ch. 1-2). Use when starting a module or service, defining SLO/SLA, discussing performance, reliability, scalability or maintenance, cloud vs self-hosted, monolith vs microservices, or OLTP vs analytics.
---
# Trade-offs and requirements

## Ch. 1: Architecture trade-offs
- **Operational vs analytical**: the operational side does point reads and writes by key, for users;
  the analytical side scans and aggregates large volumes, for analysis and data science. Separating
  them (warehouse, data lake) keeps one from degrading the other, at the cost of moving data.
- **Record vs derived**: the system of record is the authoritative version; caches, indexes, views and
  models are derived and must be rebuildable. Declare which is which and how each derived is updated.
- **Cloud vs self-hosting**: a managed service trades control and predictability for less operations
  and elasticity. Weigh team skill, variable load, lock-in and cost. Cloud-native separates storage
  (object store) from compute.
- **Distributed vs single node**: distribute for fault tolerance, scale, geographic latency, elasticity
  or legal requirements. Every network call can fail. If it fits on one node, start there.
- **Microservices and serverless** mainly solve team autonomy, at operational and consistency cost.
- **Law and society** are requirements from design time, including data minimization.

## Ch. 2: Non-functional requirements
- The social-network timeline case study shows the trade-off between work at write time (materialize)
  and at read time (query), and how extreme cases (accounts with many followers) need hybrid treatment.
- **Performance**: throughput and response time. Latency, service time and queueing are not the same
  thing. Use p50, p95, p99; the mean hides the tail. Never average percentiles. A request with several
  dependencies amplifies the tail. Retries without backoff cause a storm.
- **Reliability**: a fault (a defective part) is not a failure (the system stops serving). Eliminate
  single points of failure. Software faults are correlated across nodes. Human error needs rollback,
  tests, gradual rollout and blameless post-mortems. Inject faults to test.
- **Scalability**: not a label. Ask: if this load grows by X, what saturates? Compare shared memory,
  shared disk and shared nothing. Do not design for hypothetical orders of magnitude.
- **Maintainability**: operability, simplicity (good abstractions against accidental complexity) and
  evolvability (make change easy; avoid the irreversible).

## Mandatory questions
What is the load today and in 12 months? Which percentile and which limit? How much data can be lost
(RPO) and how much downtime is allowed (RTO)? What is the record? What is expensive to undo?

## In Lattinus [Inference]
- Break the 24 h SLA into a per-stage budget and measure data freshness (acquisition to alert), not
  just API latency.
- Useful load parameters: scenes/day, GB/scene, AOIs, plots, IoT reads/s, reprocessing peaks.
- Edge and cloud on the same contracts is evolvability; test both topologies.
