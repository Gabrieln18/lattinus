---
paths:
  - "**/*.py"
  - "docs/architecture/**"
---
# Architecture Rules (all layers)

- Layers are architecture decisions; workspace members are code decisions. Do not create a member
  just because a layer exists.
- Cross-cutting capabilities (Observability, Managed Storage, Platform Management) expose **contracts**
  and are consumed through the Lattinus SDK, not duplicated per module.
- Each module keeps operational autonomy: deployable independently in cloud, or composed in a
  monolithic edge deployment. Do not introduce hidden coupling between modules.
- Modules talk to each other through **contracts** (IF = interfaces, EVT = events), never by importing
  another module's internals.
- Adding a member: Case A (existing domain) → create `src/<pkg>`, `tests/`, `pyproject.toml`; add path to
  `members` and `testpaths`; `uv sync --all-packages`; validate import; `uv lock --check`; commit.
  Case B (new layer): one module → directly at root; several independent lifecycles → grouping directory
  without `pyproject.toml` (like `transformation/`). Use `/new-module` or the `lattinus-add-module` skill.
- Decision rule: *Will this domain have more than one module with independent lifecycles?* Yes → grouping
  directory with submodules. No → module at the root.
- **No architectural rule hidden in code.** If a new rule emerges while implementing, it rises to an
  ADR/ARQ before becoming code.

## Layer-specific notes
- **Ingestion (1.1):** only point of contact with external providers; isolates credentials, rate limits and source formats.
  Internal `catalog` = operational acquisition record, **not** the platform Metadata Catalog (1.3).
- **Transformation (1.2):** declarative SDK hides distributed processing. Jaguar = Dask/Xarray; Mirage = Sedona/Spark.
- **Metadata Catalog (1.3):** searchable representation of datasets/assets; never stores primary data.
- **Data Management (1.4):** identity, contract, state, version, quality, lineage, publication, governance; never stores bytes.
- **SDK (1.9):** Resources, Capabilities, Operations, Composition; abstracts engines/services/infrastructure.
- **Serving API (2.1):** unified front door (REST, GraphQL, AI, streaming).
- **AI & Intelligence (2.2):** governs foundation models (local or third-party), agents, runtimes, tools.
- **WebUI (2.3):** likely outside the Python uv workspace; decide location via ADR.
- **Colab (1.7) / Edge (1.8):** hypotheses only.
