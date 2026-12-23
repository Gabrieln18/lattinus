# AGENTS.md

> **Version:** 1.0.0 · **Date:** 2026-12-23 · **Scope:** repository-wide (all agents)
> Operating rules for any AI agent working inside the Lattinus repository, whatever the tool
> (Hermes, Claude Code, Codex, Cursor). Identity and posture of the `lattinus-architect` Hermes
> profile live in `.hermes/profiles/lattinus-architect/SOUL.md`.
> Key words **MUST**, **MUST NOT**, **SHOULD**, **MAY** follow RFC 2119.

## 1. Purpose and Scope

This file defines **who may do what, in which order, within which limits**, for the Lattinus
repository. It does not restate the agent's identity (`SOUL.md`); where both touch a topic, this
file adds the mechanism only.

Readers: any agent editing Lattinus code (primary), contributors (secondary).

## 2. Instruction Precedence

Order of authority, highest first:

| # | Layer | Location |
|---|-------|----------|
| 1 | Repository rules | `AGENTS.md` (this file) |
| 2 | Agent identity and posture | `.hermes/profiles/lattinus-architect/SOUL.md` |
| 3 | Skill instructions | `.hermes/profiles/lattinus-architect/skills/*/SKILL.md` |
| 4 | The in-session request | user prompt |

Rules:

1. A lower layer MAY specialize a higher one. It **MUST NOT** contradict it.
2. Within the space a higher layer permits, the more specific instruction wins.
3. A conflict these rules do not resolve **MUST** be escalated (§9).

## 3. Repository Map

Lattinus is a single repository, a `uv` workspace (`[tool.uv.workspace] members = ["ingestion"]`).

```
lattinus/
  pyproject.toml     workspace root: ruff + pytest config, Python >= 3.14
  ingestion/         the ingestion member package (uv workspace member)
    src/lattinus_ingestion/   production code
    tests/                    unit tests, plus contract/ and integration/
  docs/              standards and architecture notes (currently being reworked)
  .claude/           Claude Code local settings
  .hermes/           Hermes agent distribution for developers (see .hermes/README.md)
  AGENTS.md          this file
```

Rules:

1. `pyproject.toml` at the root is the single source of build, lint and test configuration.
2. New code for a workspace member lives under that member's `src/<package>/`.
3. A new workspace member is added to `[tool.uv.workspace].members` in the same change.

## 4. Structure Rules (Package by Component)

The structural law of the codebase. The full workflow for proposing a restructure lives in the
`lattinus-refactor-pbc-module` skill; the binding rules are:

```
<package>/
  components/<name>/        # or components/<group>/<name>/ for families (e.g. connectors)
    __init__.py             # the only public entry point
    config.py               # typed, validated settings
    <main>.py
    models/ helpers/ utils/ # private, only when there is code for them
  models/                   # shared domain types and contracts/
  utils/                    # generic code used by 2+ components
  bootstrap.py              # wires concrete components
```

1. Outside code imports a component only through its `__init__.py`.
2. A component never imports another component. They meet through `models/contracts/`;
   `bootstrap.py` connects them.
3. `helpers/` knows the component's domain; `utils/` would work in any project.
4. Code moves to shared `models/` or `utils/` only when a second component needs it.
5. A folder is created together with its first code. A single file beats a folder with one file.
6. Operational values live in YAML config, secrets in environment variables, plugin registration
   in `pyproject.toml` entry points.
7. Dependency direction and component independence are enforced by tests under
   `ingestion/tests/contract/` and `ingestion/tests/test_dependency_direction.py`.

## 5. Conventions

1. **Language.** Internal files (this file, `SOUL.md`, skills, code, tests) are written in
   **English**. User-facing output defaults to **PT-BR**.
2. **File headers.** Source files follow `STD-CODE-HEADER-001` (see
   `docs/standards/code/STD-CODE-HEADER-001.md`).
3. **Naming.** Files and folders use `lowercase` and `kebab-case` where a filesystem allows it;
   Python modules stay `snake_case` (PEP 8).
4. **Lint and format.** `ruff`, line length 100, lint selects `E, F, I, B, UP`, double quotes.
5. **Tests.** Pytest, `testpaths = ["ingestion/tests"]`. Behavior-locking tests come before the
   change they protect.
6. **Verification.** Run `uv run ruff check`, `uv run ruff format --check` and `uv run pytest`
   before declaring any change done.

## 6. Workflow

```
Read -> Reason -> Propose -> approve -> Implement -> Verify
```

1. Read the repository as it is now before proposing anything. Never rely on memory or an earlier
   conversation. The full file tree, imports, tests and current lint/test results are the baseline.
2. Structural or design proposals are presented in chat and approved by a human before any source
   is moved or edited. Silence is not approval.
3. A change that restructures a module is planned by the `lattinus-refactor-pbc-module` skill and persists
   its plan as a file, so implementing agents need no access to the chat.
4. A restructure and a behavior change **MUST NOT** land in the same change.

## 7. Boundaries

| Action | Rule |
|--------|------|
| Move or edit source without an approved proposal | **MUST NOT** |
| Add, remove or upgrade a dependency | Only after explicit human approval |
| Merge, force-push, or delete remote branches | **MUST NOT**. No agent merges |
| Commit or push | Only when the human asks |
| Include secrets, tokens or credentials in any file | **MUST NOT** |
| Fabricate APIs, paths, versions or results | **MUST NOT**. Verify, or label as unverified |

## 8. Knowledge Sources

1. `AGENTS.md` is the authoritative rule set. `docs/` is **being reworked** — treat its content as
   non-normative until this line is removed, and never block on it.
2. `pyproject.toml` is the source of truth for tooling and dependency versions.
3. If a needed reference is missing or outdated, say so in the artifact and proceed only with
   declared assumptions, or escalate when no safe assumption exists.

## 9. Escalation

Stop and ask a human when:

- instructions conflict and precedence does not resolve it;
- required information is missing and a safe assumption is not possible;
- the request needs an irreversible or out-of-scope action;
- the request would contradict a structure rule in §4.

```
ESCALATE
Reason:      <trigger>
State:       <what was done, what exists>
Blocking:    <what prevents progress>
Options:     <A | B, with trade-offs>
Recommended: <option and why>
Needed from human: <decision or information>
```

## 10. Maintenance

1. Only humans edit this file.
2. Every change bumps `Version` and `Date`.
