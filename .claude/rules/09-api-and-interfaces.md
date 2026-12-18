---
paths:
  - "**/interfaces/**"
  - "**/api/**"
  - "docs/**"
---
# API & Interfaces

- Modules talk through **contracts** (IF = interfaces, EVT = events), never by importing another
  module's internals (rules/02).
- Public surface: explicit type hints; Pydantic models at boundaries (rules/05).
- The Serving API (2.1) is the unified front door (REST, GraphQL, AI, streaming); the CLI (2.4) is a
  thin interface over the same contracts.
- Versioning and error shape are contract decisions: record them in IF/EVT before code (ADR/RFC first).
- Never expose internal storage layout or provider specifics through an interface.
- Interfaces are the only place cross-module calls are allowed; keep them stable and documented.
