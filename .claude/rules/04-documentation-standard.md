---
paths:
  - "docs/**"
  - "**/*.md"
---
# Documentation Standard

## Canonical document order
1 Technical Overview · 2 Architecture (ARQ) · 3 Stack (STK) · 4 Interface Contract (IF) · 5 Event Contract (EVT) ·
6 Codebook (COD) · 7 Developer Guide (DEV) · 8 ADR · 9 RFC · 10 Platform Integration (INT) · 11 Reference/Glossary (REF) · 12 README

## Document family per layer
01 Foundation (ARQ, DEV, COD, REF) · 02 Engineering (implementation) · 03 Architecture Governance (ADR, RFC) ·
04 Platform Integration (INT, IF, EVT) · 05 Reference & Templates

## Selection rule
Overview describes · ARQ structures · STK selects technologies · IF/EVT specify contracts · COD normalizes
operational vocabulary · DEV guides implementation · ADR records decisions · RFC discusses proposals ·
INT explains cross-cutting integration · REF holds terminology.

## Status lifecycle
`Draft → Proposed → Accepted → Deprecated / Superseded`
ARQ-001, STK-001, ADR-001, DEV-001, IF-001, INT-001 stay **Proposed** until M06 proves them.
After M06 review: was `BaseConnector` enough? Did the Runtime/Orchestration split work? Was SDK integration
adequate? Do the operational states cover real failures?

## Template envelope and placeholders
Preserve heading hierarchy, semantic role and metadata envelope. Placeholders `{{...}}` are filled **only**
with evidence or an explicit decision: `{{DOCUMENT_ID}}`, `{{TITLE}}`, `{{OWNER}}`, `{{DATE}}` (ISO `YYYY-MM-DD`),
`{{VERSION}}`, `{{SOURCE}}`, `{{RELATED_DOCS}}`.

## Agent conduct in docs
- Do not convert a hypothesis into a decision.
- Do not change contracts, ownership, status or normative architecture without evidence or approval.
- Mark unknowns as `TBD` with an owner, never invent them.
- Change workflow: architectural change → ADR/RFC → ARQ/IF/EVT/STK/COD as impact requires → implementation → tests → docs update.

Use the `lattinus-doc-author` skill for any new document.
