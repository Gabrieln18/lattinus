---
name: lattinus-adr
description: Record an architecture decision as an ADR (or open an RFC) for Lattinus. Use whenever a new architectural rule, boundary, technology choice, or contract change emerges, or the user says "record this decision", "should this be an ADR", or an implementation would introduce a rule not yet documented.
---

# Lattinus ADR / RFC

1. Search `docs/architecture/` for existing ADR/RFC IDs; pick the next number (`ADR-00N`).
2. Decide: still debating → **RFC**; decided → **ADR**. Never promote an RFC without approval.
3. Use `lattinus-doc-author/templates/adr.md` (or `rfc.md`). Status starts at `Proposed`.
4. List impacted docs (ARQ, IF, EVT, STK, COD) and update or open tasks for them.
5. Change workflow: ADR/RFC → ARQ/IF/EVT/STK/COD → implementation → tests → docs.
6. Reference the ADR in the PR description and commit body.

**Done when:** the ADR/RFC file exists with a valid ID and status `Proposed`, the impacted docs
(ARQ/IF/EVT/STK/COD) are listed, and the PR/commit references it. Verify by reading the file back.
