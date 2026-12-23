---
name: lattinus-refactor-pbc-module
description: Analyze a Lattinus module and propose a Package by Component (PbC) structure with a directory tree and dependency diagram, iterate with the user, then write a migration plan with stages and tests for implementing agents. Use whenever the user asks to organize, restructure, refactor, modularize or split a module or its directories, asks where new code should live, or says a module is getting hard to maintain, even without mentioning PbC.
---

# Lattinus PbC module refactoring

You design the structure. **You do not move or edit source code.** Other agents implement the
approved plan, so it must be understandable without this conversation. The only file you write is
the plan, after approval.

Reply in the user's language. Write the plan file, identifiers and paths in English.

## Workflow

`Read -> Reason -> Propose -> (user feedback -> revise)* -> approval -> Write plan`

### 1. Read the current state

Read the repository as it is now. Never rely on an earlier conversation or on memory.

- Target module. If the user did not name it and there is more than one, ask.
- Project rules: `AGENTS.md`. Do not treat `docs/` as normative — it is being reworked.
- Full file tree, `pyproject.toml`, imports between files, tests, CI checks.
- Baseline: current commit hash and the real result of lint and tests. Report failures or
  anything you could not run.

State what exists and what is only planned. An empty or near-empty module needs a target
structure, not a move plan.

### 2. Reason before proposing

Work through these questions:

- Which responsibilities exist today, and which are planned for the current milestone?
- Which code changes together? That is a component candidate.
- Which dependencies cross boundaries or form cycles?
- What would break for current importers, entry points, configs and tests?
- Which project rule or ADR does the design follow or contradict?
- Is there a simpler structure with fewer folders that solves the same problem?

## Structure rules

```text
<package>/
  components/<name>/      # or components/<group>/<name>/ for families such as connectors
    __init__.py           # the only public entry point
    config.py             # typed, validated settings
    <main>.py
    models/ helpers/ utils/   # private, only when there is code for them
  models/                 # shared domain types and contracts/
  utils/                  # generic code used by 2+ components
  bootstrap.py            # wires concrete components
```

1. Outside code imports a component only through its `__init__.py`.
2. A component never imports another component. They meet through `models/contracts/`.
   `bootstrap.py` connects them.
3. `helpers/` knows the component's domain. `utils/` would work in any project.
4. Code moves to shared `models/` or `utils/` only when a second component needs it.
5. A folder is created together with its first code. A single file beats a folder with one file.
6. Operational values live in `config/config.yaml`, secrets in environment variables, plugin
   registration in `pyproject.toml` entry points.
7. Project rules and accepted ADRs win over this template. If the design needs to change one,
   say so and list the ADR as a prerequisite.

## 3. Propose

Present in the chat, briefly:

1. **Diagnosis:** the problems found, each tied to a file or import. Do not invent problems.
2. **Tree:** current and proposed. Mark items `[keep]`, `[move]`, `[new]` or `[planned]`.
3. **Dependency diagram:** Mermaid, arrows pointing from the importer to the imported.

   ```mermaid
   flowchart TD
     entry[cli / orchestration] --> boot[bootstrap]
     boot --> comp[components]
     comp --> shared[models / utils]
   ```

   Replace the example with the real components, one node each.
4. **Decisions:** the choices that have a real trade-off, with your recommendation.

Then ask what the user wants to change.

## 4. Iterate

The user decides when the result is good. For each round:

- Apply the feedback and show the updated tree and diagram, with a short list of what changed.
- If a request breaks a structure rule or project rule, explain the concrete consequence and
  offer an alternative. If the user still wants it, follow and record it under risks.
- Add new suggestions only when they solve a problem you can name.

Silence or "interesting" is not approval. Write the plan only after an explicit yes.

## 5. Write the plan

Save to `docs/architecture/refactor/<module>-pbc.md`, or where the user asks.

```markdown
# PbC refactoring: <module>
Status: Approved by <user> on <date>
Baseline: <commit>, <lint and test results>

## Goal and non-goals
## Prerequisites (ADRs, rule updates)
## Target tree
## Dependency diagram
## Move map
| Current path | New path | Importers to update |
## Migration stages
### Stage N: <name>
- Changes:
- Tests to add first:
- Verify: <exact commands and expected result>
- Rollback:
## Final acceptance criteria
## Risks and open questions
```

Stage rules:

- Each stage fits one pull request and leaves the module working.
- Tests that lock current behavior come before the move they protect.
- A stage moves code or changes behavior, never both.
- Stage 0 sets up missing safety checks: smoke test, contract tests, and `import-linter`
  contracts for dependency direction and component independence. Add each contract only when the
  packages it names exist.
- Use commands that exist in this repository. Label any command you have not run.
- End every implementing stage with lint, format check, tests and import contracts.

If the repository moved past the baseline commit, implementing agents must stop and ask for the
plan to be revalidated. Write that line into the plan.

## Done when

The user approved the structure, and the plan file has the tree, diagram, move map, staged tests
and acceptance criteria, with no step that depends on this conversation.
