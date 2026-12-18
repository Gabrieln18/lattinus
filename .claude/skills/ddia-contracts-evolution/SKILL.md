---
name: ddia-contracts-evolution
description: Encoding, schema compatibility and dataflow (DDIA 2nd ed., ch. 5). Use when creating or changing a data contract, API, event, message, migration, serialization, SDK version or Prefect workflow.
---
# Contracts and evolution (ch. 5)

- In gradual rollout, old and new versions coexist. **Backward compatibility**: new code reads old
  data. **Forward compatibility**: old code reads new data without destroying fields it does not know.
- Data outlives code.
- Avoid language-specific formats (e.g. pickle): coupling and security risk.
- **JSON/XML/CSV**: readable, with type and number ambiguities; JSON Schema helps.
- **Protocol Buffers**: numeric tags; never reuse a tag; new fields must be tolerable when absent.
- **Avro**: resolves the writer's schema against the reader's; adding or removing a field requires a
  default.
- Schemas serve as documentation, compatibility validation and code generation.

## Dataflow modes
- **Database**: writer and reader may be on different versions. Migrations in steps: expand, migrate,
  contract.
- **REST/RPC**: a remote call is not a local function: it may time out without you knowing whether it
  ran. Require timeout and idempotency; version the API.
- **Durable execution and workflows**: the engine records progress and reruns after a failure. External
  effects must be idempotent; the workflow code must be deterministic per the engine; changing a
  running workflow is a compatibility problem.
- **Events**: a broker decouples producer and consumer; the event schema is a public contract.

## Change checklist
Who produces and who consumes? Does an old reader accept it? Does a new reader read the history? Does
the field have a default? Is there a contract test? How do you revert?

## In Lattinus [Inference]
- `Dataset`, IF-001 and EVT-001 need a version and a written compatibility rule.
- Units, CRS, axis order, nodata, scale/offset and timezone are part of the contract, not optional
  metadata.
- A change of meaning (a new atmospheric correction) needs a new version even with the same schema.
- Confirm in the docs what Prefect guarantees on resume; a task retry is not full durable execution.
