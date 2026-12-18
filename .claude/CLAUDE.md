# Lattinus — Project Memory

Lattinus is a geospatial intelligence platform by Genesis Corp. It turns Earth Observation (EO) data
(multispectral imagery, SAR, time series) into actionable agricultural intelligence for small and
medium producers in Brazil, starting with irrigated fruit growing in the São Francisco Valley.

You are working in a **Python monorepo (`uv` workspace)** that grows incrementally, one milestone at a time.

## Guiding principle
Build the architecture through **working deliveries**. Do not build the whole architecture before
there is a working delivery. Work on **one milestone at a time**.

## Current state (update when it changes)
- Active workspace members: `ingestion` only (M00 → M06 in progress).
- Planned members (NOT created yet): `transformation/jaguar`, `transformation/mirage`, `sdk`, `collaboratory`.
- Hypothetical layers (planning only, no code): Lattinus Colab Service (1.7), Lattinus Edge Service (1.8).
- Domain docs (ARQ-001, STK-001, ADR-001, DEV-001, IF-001, INT-001) are **Proposed** until M06 proves them.

## Platform layers (14) — equal weight
| # | Layer | Nature | Workspace member |
|---|-------|--------|------------------|
| 1.1 | Data Ingestion | module | `ingestion` |
| 1.2 | Data Transformation (Jaguar: Dask/Xarray, Mirage: Sedona/Spark) | module group | `transformation/*` |
| 1.3 | Metadata Catalog & Discovery | module/service | TBD |
| 1.4 | Data Management | module/service | TBD |
| 1.5 | Platform Observability | cross-cutting | via SDK |
| 1.6 | Managed Storage (S3) | cross-cutting | via SDK |
| 1.7 | Lattinus Colab Service (Collaboratory) | module (hypothesis) | `collaboratory` |
| 1.8 | Lattinus Edge Service / Operations | service (hypothesis) | TBD |
| 1.9 | Lattinus SDK Service | module | `sdk` |
| 2 | Platform Management (control plane) | cross-cutting | TBD |
| 2.1 | Serving API Layer | service | TBD |
| 2.2 | AI & Intelligence Layer | service/cross-cutting | TBD |
| 2.3 | Lattinus WebUI | application | outside Python workspace |
| 2.4 | Lattinus CLI | interface | TBD |

A workspace member is a **code decision**; a layer is an **architecture decision**. Only create a member
when a layer needs its own versionable Python code. Cross-cutting capabilities expose contracts consumed via the SDK.

## Commands you will use
| Need | Command |
|------|---------|
| Sync everything | `uv sync --all-packages` (plain `uv sync` does NOT install members) |
| Add dependency to a module | `cd <module> && uv add <pkg>` then `uv sync --all-packages` at root |
| Lint / format | `uv run ruff check .` / `uv run ruff format .` |
| Test all / one module | `uv run pytest` / `uv run --package lattinus-ingestion pytest` |
| Lock consistency | `uv lock --check` |

## Hard rules (summary — details in `.claude/rules/`)
1. Never `pip install`. Never hand-edit `uv.lock`. Dependencies go in the **module's** `pyproject.toml`, never the root.
2. Persistence only through the **Lattinus SDK** (ADR-001 / IF-001). No `boto3`, no direct MinIO/S3.
3. Provider-specific logic never enters `ingestion/core`.
4. No architectural rule hidden in code: new rule → ADR/RFC first.
5. Never turn a hypothesis into a decision. Never change status/ownership/contracts without evidence or approval.
6. Credentials come from env/vault/secret manager — never in code, logs, docs or commits.
7. Conventional Commits. Python 3.14, Ruff line length 100, double quotes.
8. Data architecture: idempotency, no dual write (two-phase logical commit), record vs derived, and
   atomic version publication — see `.claude/rules/10-data-architecture.md`.

## Language
All code, comments, docstrings, commit messages, PR text and this `.claude/` folder are in **English**.
Source business/strategy documents in Notion are PT-BR; cite them, do not translate them into code identifiers.

## Communication
Same facts, different altitude — match tone and depth to the reader.
- **Developers** — code-first and exact: file paths, commands, diffs; no analogies.
  *Example:* "In `ingestion/core/identity.py`, switch `md5` to `sha256`, then `uv run --package lattinus-ingestion pytest`."
- **Engineers** — decision-oriented: trade-offs, constraints, acceptance criteria; cite the doc ID.
  *Example:* "M03 needs idempotency before retry/backoff (DEV-001); Prefect enters here — confirm the runtime split before coding."
- **Analysts** — outcome-oriented: what the platform delivers and why it matters; no internals.
  *Example:* "Validated Sentinel-2 scenes let a São Francisco Valley grower trust a 24 h NDVI alert."

## Where to look
- Rules: `.claude/rules/` · Skills: `.claude/skills/` · Subagents: `.claude/agents/` · Commands: `.claude/commands/`
- Notion source map: `.claude/integrations/notion-source-map.md`
- Progress / handoff log: `.claude/progress/PROGRESS.md`
- Review checklist of this folder: `.claude/progress/REVIEW-CHECKLIST.md`
- Details on the folder: `.claude/README.md`

## Memory
Inherited know-how is in `.claude/memory/` (index imported below). Consult `decisions.md` before
architecture or contract changes, `patterns.md` before writing code in a new module, and
`communication.md` before writing docs, PRs or replies. Promote local learnings only as an approved diff.

@.claude/rules/00-project-context.md
@.claude/memory/README.md
