# `.claude/` for Lattinus

Claude Code configuration for the Lattinus monorepo. Derived from the Lattinus Notion workspace
(Getting Started Repo v2.1, Platform Architecture, Development Guides, Markdown Templates).

```
.claude/
├── CLAUDE.md              project memory (loaded every session)
├── settings.json          permissions + hooks (team-shared, balanced strictness)
├── rules/                 modular rules (00–10); some are path-scoped
├── skills/                reusable workflows: lattinus-* (docs, ADR, module, milestone, connector) + ddia-* (data-intensive decisions, 7)
├── agents/                specialist subagents, single mode (see "Agents" below)
├── commands/              slash commands (/sync, /check, /test, /new-adr, ...)
├── hooks/                 scripts invoked by settings.json
├── memory/                official, versioned know-how (index + decisions/patterns/communication)
├── integrations/          Notion map, MCP example, GitHub/CI notes, RAG, repo-meta templates
├── knowledge/             support material + index; DDIA package kept as origin (skills promoted to skills/)
└── progress/              PROGRESS.md (handoff) + REVIEW-CHECKLIST.md
```

## Install
1. Copy `.claude/` to the repository root (next to `pyproject.toml`).
2. `chmod +x .claude/hooks/*`
3. Optional: copy `.claude/integrations/mcp.example.json` to `./.mcp.json` and adjust.
4. Personal overrides go in `.claude/settings.local.json` (git-ignored).

## OpenClaude compatibility
OpenClaude is a Claude Code fork, but it renamed the **project** config directory from `.claude/`
to `.openclaude/` (its binary hardcodes `PROJECT_CONFIG_DIR_NAMES=[".openclaude"]`). It does **not**
read `.claude/`, `~/.claude`, or `CLAUDE_CONFIG_DIR`; `OPENCLAUDE_CONFIG_DIR` only relocates the
home config dir (`~/.openclaude`), not the project one. There is no setting to rename it.

To let OpenClaude read this folder without duplicating it, add a symlink at the repository root:

```bash
ln -s .claude .openclaude      # .openclaude -> .claude (relative, root-level)
```

Verify inside the project:

```bash
openclaude skills list         # should list the .claude/skills entries, not "0 enabled"
```

Rules of thumb:
- **Single source of truth.** The symlink is a pointer — never copy `.claude/` into `.openclaude/`.
  Edit only `.claude/`; OpenClaude follows the link, so new agents, commands, skills, rules and
  `CLAUDE.md`/`settings.json` changes apply with no extra step.
- **Restart to pick up new artifacts.** Skills, agents and commands are scanned at session start; a
  newly added file may not appear in an already-open session until OpenClaude restarts.
- **Keep the link at root and relative.** It holds while `.openclaude` and `.claude` sit side by side
  in the repo root. Moving or deleting `.claude/` alone breaks the link.
- **Git.** `.openclaude` shows up untracked like `.claude/`. Add it to `.gitignore`, or commit the
  link if the team wants OpenClaude configured out of the box.
- **Do not blanket-copy** `.claude/` into `.openclaude/`: the two copies would silently diverge.
  `.claude/settings.local.json` and hooks that call `.claude/hooks/*` keep working, since `.claude/`
  still exists on disk.

## Strictness profile: balanced
- **Blocked:** `pip install`, editing `uv.lock`, `boto3` additions, reading `.env*`, force-push, `rm -rf`.
- **Automatic:** Ruff format + fix after every Python edit; boundary audit after edits in `ingestion/`.
- **Everything else:** allowed or prompted normally.

## Agents (single mode)
Eight roles, one per agent, invoked directly by the user — no orchestrator, no managed team, no
`task.md` contract and no delegation. Each agent is self-sufficient: it does the work and reports.
When a task belongs to another artifact class it stops and names the agent to invoke instead, which
keeps token consumption to one context instead of a team.

| Agent | Owns | Model | Memory |
|-------|------|-------|--------|
| `architect` | design, ADR/RFC proposals, dependency analysis, implementation plans | opus | project |
| `software-engineer` | code, tests, API specs | sonnet | project |
| `data-engineer` | ingestion, pipelines, data contracts, data quality | sonnet | project |
| `geospatial-engineer` | raster/vector, CRS, EO, Dask/Xarray, Sedona | sonnet | project |
| `ai-engineer` | agent/prompt design, LLM integration, evaluators, fallbacks | sonnet | project |
| `devops-sre` | containers, observability, deployment, security definitions | sonnet | project |
| `technical-writer` | README, CONTRIBUTING, CHANGELOG, runbooks, guides | sonnet | project |
| `reviewer` | verdict on any artifact; SDK-boundary audit (read-only, no write tool) | opus | — |

The SDK-boundary audit is a `reviewer` checklist (`/boundary-audit`), not a separate agent. Change a
model with the `model:` field in the agent's frontmatter (`inherit` follows the session model).
Builders carry `memory: project` (`.claude/agent-memory/<agent>/`); `reviewer` stays read-only, no memory.

The `architect` agent carries the DDIA decision method (provenance tags, ≥2 options, failure and
evolution analysis). The `reviewer` runs a data-intensive (DDIA) checklist on any data-model,
contract, pipeline or publish change.

## Conventions — adding to `.claude/`
| Artifact | Location | How |
|---|---|---|
| Rule | `rules/NN-<topic>.md` | Add `paths:` frontmatter when it applies to part of the codebase only; without it the rule loads every session. One topic per file. |
| Skill | `skills/<name>/SKILL.md` | Frontmatter `name` + `description` (what it does + when to use). Templates go under `templates/`. |
| Agent | `agents/<role>.md` | Frontmatter `name`, `description` (when to delegate), `tools`, `model`; add `memory: project` for builders — not for read-only agents. |
| Command | `commands/<verb>.md` | Frontmatter `description` + `argument-hint`. Keep it a thin wrapper that delegates to a skill or agent. |
| Hook | `hooks/<name>.{sh,py}` | Register in `settings.json` under the right event/matcher; stdlib only; exit 2 to block. |
| Knowledge | `knowledge/<material>/` | Support material (not loaded every session); add a row to `knowledge/README.md`. |
| Memory | `memory/` | Official, versioned know-how; promote only as an approved diff (see `memory/README.md`). |

Everything under `.claude/` is in English. Propose changes as a diff and wait for approval before applying.

## Maintenance
Update the "Current state" block in `CLAUDE.md` when a milestone closes or a member is added.
Rules in `rules/` mirror Notion decisions; when an ADR changes, change the rule in the same PR.
Folder-level progress and the running change log live in `progress/PROGRESS.md` — update it whenever
the folder changes. The review checklist lives in `progress/REVIEW-CHECKLIST.md`.
