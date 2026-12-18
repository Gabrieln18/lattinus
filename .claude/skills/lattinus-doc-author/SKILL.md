---
name: lattinus-doc-author
description: Create or revise Lattinus technical documents (Overview, ARQ, STK, IF, EVT, COD, DEV, ADR, RFC, INT, REF, README) following the canonical Lattinus documentation standard. Use this whenever the user asks to write, draft, update, or review any technical or architecture document, contract, glossary, or developer guide for a Lattinus layer, even if they do not name the document type.
---

# Lattinus Doc Author

## Steps
1. Identify the **layer** (1.1–2.4) and the **document type** using the selection rule:
   Overview describes · ARQ structures · STK selects technologies · IF/EVT specify contracts · COD normalizes
   vocabulary · DEV guides implementation · ADR records decisions · RFC discusses proposals · INT explains
   integration · REF holds terminology.
   For ADR/RFC, the decision workflow (numbering, status, impact, RFC→ADR) lives in the `lattinus-adr`
   skill — use it to record the decision; this skill supplies the template and format.
2. Copy the matching template from `templates/` (see index below). Keep heading hierarchy and metadata envelope.
3. Fill `{{placeholders}}` **only** with evidence or explicit decisions. Unknown → `TBD (owner: ...)`.
4. Set status to `Draft` (new) or keep `Proposed` for Ingestion core docs until M06.
5. Add `{{RELATED_DOCS}}` with IDs (e.g. ARQ-001, ADR-001).
6. Save to `docs/architecture/`, `docs/development/` or `docs/guides/` according to type.
7. Never turn a hypothesis (Colab, Edge) into a decision.

## Template index
- Every template starts from `templates/_envelope.md` (the shared metadata envelope).
- `templates/adr.md` · `templates/rfc.md` · `templates/arq.md` · `templates/stk.md`
- `templates/if.md` (also use for EVT with event fields) · `templates/dev.md` · `templates/ref.md`

For types without a bundled template (Overview, COD, INT, README), reuse `arq.md` headings that apply and keep the envelope.

## Output checklist
- ID, title, owner, date (ISO), version, status, source, related docs present.
- Statements traceable to a source or marked TBD.
- English text; PT-BR only in quoted source titles.
