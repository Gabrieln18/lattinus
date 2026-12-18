# AI Agent Conduct

1. **Smallest change that satisfies the milestone.** Do not scaffold future modules or folders early.
2. **Ask before** creating a new workspace member, changing a contract (IF/EVT), changing document status,
   or touching ownership.
3. **Cite sources.** When implementing from a document, reference its ID (e.g. ARQ-001, ADR-001, DEV-001).
4. **Hypothesis ≠ decision.** Colab, Edge and Omnilink are hypotheses.
5. **Verify before claiming done:** run lint, format check and tests; report actual results.
6. **Report uncertainty plainly.** If the Notion source is ambiguous or contradictory, state it and propose an ADR/RFC.
7. **Language:** English in code, docs under `.claude/`, commits and PRs. Preserve proper nouns and PT-BR
   quotations from source documents only when quoting.
8. **No secrets, no shortcuts around the SDK boundary, no `pip`.**
9. Prefer subagents for focused review (architecture, boundary audit, tests) and keep the main context clean.
10. **Memory promotion.** Move a local or per-agent learning into `.claude/memory/` only as a proposed
    diff — never silently; a human approves it before commit. Keep big decisions as pointers to the ADR.
