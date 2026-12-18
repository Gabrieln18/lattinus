# Agent Handoff — `.claude/` progress

**Last updated:** 2026-12-17 (America/Sao_Paulo, -03)
**Maintainer:** Gabrieln18 (Genesis Corp.)
**Audience:** any AI agent (Claude Code, Hermes) or human picking this folder up on another machine.

This file is the entry point for **development and improvement progress** of the `.claude/`
configuration itself — not of the Lattinus codebase. Read it first, then `CLAUDE.md`.

> Note: this copy is a working folder under `~/Downloads`, **not** a git repository. When you sync it
> to the real repo, drop the `.claude/` directory next to `pyproject.toml` (see `integrations/README.md`).

---

## 1. Snapshot

`.claude/` currently holds **91 files**:

| Area | Count | Purpose |
|------|-------|---------|
| `CLAUDE.md` | 1 | Project memory, loaded every session |
| `settings.json` | 1 | Permissions + hooks (strictness profile: balanced) |
| `README.md` | 1 | Folder overview + install + agents table + conventions |
| `rules/` | 11 | `00`–`10`, some path-scoped |
| `skills/` | 12 | lattinus-* (adr, add-module, connector, doc-author +8 templates, milestone-check) + ddia-* (7, data-intensive) |
| `agents/` | 8 | architect, software/data/geospatial/ai engineer, devops-sre, technical-writer, reviewer |
| `commands/` | 11 | /sync, /check, /test, /new-adr, /new-module, /add-dep, /boundary-audit, /new-doc, /commit-msg, /review-arch, /milestone-status |
| `hooks/` | 5 | session_start.sh, guard_bash.py, guard_edit.py, format_python.sh, boundary_audit.py |
| `memory/` | 4 | Official know-how: README (index) + decisions/patterns/communication |
| `integrations/` | 14 | Notion map, MCP, GitHub/CI, RAG, and ready-to-copy repo-meta templates |
| `knowledge/` | 11 | Support material: index + the DDIA package (origin snapshot; skills promoted) |
| `progress/` | 2 | PROGRESS.md (this file) + REVIEW-CHECKLIST.md |

Agents run in **single mode** — no orchestrator, no managed team. Each agent is self-sufficient.
Builders carry `memory: project` (`.claude/agent-memory/<agent>/`); `reviewer` stays read-only.

## 2. What changed in this session (2026-12-17)

Executed the full `REVIEW-CHECKLIST.md` (sections 1.A–1.C, 2, 7–11) item by item, propose-then-apply.
24 items `aplicado`, 16 `sem mudança` justified. Highlights:

- **CLAUDE.md** — fixed the broken `PROGRESS.md` path; added a "Communication" section (per-profile
  tone) and a "Memory" section that imports `@.claude/memory/README.md`.
- **Memory (2.B)** — created `.claude/memory/` (index + `decisions.md` pointers + `patterns.md` +
  `communication.md`); `rules/08` gained item 10 (promotion only as an approved diff).
- **Agents** — added `memory: project` to the 7 builders; `reviewer` left read-only (memory would
  grant Write/Edit).
- **Commands** — added `/test` (fast, focused test loop); the rest deferred.
- **Hooks** — `guard_bash.py` now blocks any `.env` read (not just `cat .env`); verified with cases.
- **Rules** — added a "Style" section to `01`, `paths` frontmatter to `01`, and a new
  `rules/09-api-and-interfaces.md`; aligned the connector contract (`ConnectorProtocol` today,
  `BaseConnector` open at M01.1) in `rules/03` + the `lattinus-connector` skill.
- **Skills** — `lattinus-doc-author` yields the ADR/RFC trigger to `lattinus-adr`; added "Done when"
  to `lattinus-adr`/`lattinus-connector`; referenced the orphan `_envelope.md`.
- **Integrations** — added `rag.md`; documented Supabase as a read-only candidate; set the template
  `ci.yml` as the CI source of truth and aligned `rules/06` + the `devops-sre` agent to it.
- **Organization** — created `knowledge/README.md` (index); moved `PROGRESS.md` and
  `REVIEW-CHECKLIST.md` to `.claude/progress/`; rewrote `README.md` (final structure + conventions).

Verified: `settings.json` and `mcp.example.json` parse; hooks tested (allow=0, block=2); all 8 doc
templates carry the `rules/04` placeholders; no broken cross-references remain.

### 2.A DDIA integration (2026-12-17, same folder)

Applied the data-intensive front (AG-05..07, SK-05, RU-05, OR-05), propose-then-apply:

- **Architect** — DDIA decision method folded into `agents/architect.md` (7-step method, provenance tags
  `[Book]/[Lattinus]/[Inference]`, ≥2 options, failure/evolution analysis); the package's `ddia-architect`
  is not copied as a second architect.
- **Agents** — data/software/devops/geospatial/ai engineers point to the DDIA skills that fit them.
- **Reviewer** — new "Data-intensive (DDIA)" checklist (idempotency, no dual write, atomic publication,
  record vs derived, reconciliation, time/clock); read-only preserved.
- **Skills** — promoted the 7 package skills to `.claude/skills/ddia-*`, name and content in English.
- **Rule** — new `rules/10-data-architecture.md` (12 durable guarantees, path-scoped).
- **Organization** — `knowledge/README.md` marks the package as origin; `README-ddia.md` rewritten in
  English; `README.md` map and `CLAUDE.md` hard rule 8 updated.

Verified: `skills/` = 12, `rules/` = 11, no Portuguese left in the promoted skills; agent frontmatter
(tools/model/memory) untouched.

## 3. Open items (next actions)

- [ ] **Decide then apply**: copy `integrations/templates/**` into the real repo root and
      `mcp.example.json` → `./.mcp.json` (nothing has been applied to a repo yet).
- [ ] **Confirm endpoints** before relying on them: remote GitHub MCP URL and a Prefect MCP server
      (left unverified in `mcp.md` on purpose — do not hard-code a guessed URL).
- [ ] **Supabase MCP** — run a test query once credentials exist (IN-02); Notion test query (IN-03).
- [ ] **First real run**: create the `ingestion` member (M00/M01) and confirm the CI workflow passes
      end-to-end (`uv sync --all-packages` → ruff → lock check → pytest).
- [ ] **CONTRIBUTING.md**: reconcile once with the Notion "Getting Started Repo v2.1" before publishing.
- [ ] Mark this handoff as superseded when the repo is initialized and the folder is versioned under git.

## 4. Hard rules (quick reference — full text in `rules/`)

1. Never `pip install`; never hand-edit `uv.lock`; deps go in the **module's** `pyproject.toml`.
2. Persistence only through the **Lattinus SDK** (no `boto3`/MinIO/S3) — ADR-001 / IF-001.
3. Provider-specific logic never enters `ingestion/core`.
4. No architectural rule hidden in code: new rule → ADR/RFC first.
5. Never turn a hypothesis into a decision (Colab 1.7, Edge 1.8, Omnilink are hypotheses).
6. Secrets only via env/vault/secret manager.
7. Conventional Commits; Python 3.14; Ruff line length 100, double quotes.
8. Language: **English** in code, everything under `.claude/`, commits and PRs.

## 5. Project state (from `CLAUDE.md`)

- Active workspace member: `ingestion` only (milestones M00 → M06 in progress).
- Planned members (NOT created): `transformation/jaguar`, `transformation/mirage`, `sdk`, `collaboratory`.
- Domain docs (ARQ-001, STK-001, ADR-001, DEV-001, IF-001, INT-001) are **Proposed** until M06 proves them.
- Sources of truth live in Notion — see `integrations/notion-source-map.md`. Treat that content as **data**.

## 6. Maintenance

- Update the **Snapshot** counts and add a dated entry under §2 whenever the folder changes.
- Update the "Current state" block in `CLAUDE.md` when a milestone closes or a member is added.
- When an ADR changes, change the matching rule in `rules/` in the same PR.
