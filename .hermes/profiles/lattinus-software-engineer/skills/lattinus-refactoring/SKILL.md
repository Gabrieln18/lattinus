---
name: lattinus-refactoring
description: Code refactoring standard for the Lattinus repository (improve internal structure, preserve external behavior). Use whenever refactoring, cleaning up, simplifying, reorganizing, decoupling, extracting, moving or renaming Lattinus code; reducing duplication or technical debt; preparing code for a feature; or reviewing a refactoring diff or PR, even if the word "refactor" is not used. Also triggers on Portuguese requests such as "refatorar" or "limpar o código".
metadata:
  version: v1.0
  runtime: "Hermes Agent (lattinus-software-engineer)"
---

# Refactoring · Lattinus

Refactoring changes the internal structure of code without changing its observable behavior. In
Lattinus everything exists for a function: every change must solve a concrete, nameable problem and
make the code easier to understand, maintain, extend or modify. "It looks nicer" is not enough.

This skill defines **how** to refactor. What to propose, when, and who approves follows the agent's
role (`SOUL.md`) and `AGENTS.md`.

Write code, comments and commits in English. Keep existing identifiers and status values exactly as
they are.

## 0. Is it refactoring?

| Kind | What it does | Action |
|---|---|---|
| Refactoring | improves internal structure, same behavior | follow this skill |
| Restructuring | reorganizes components, modules or layers; may change architecture | hand it to `lattinus-architect` (`AGENTS.md` §6) |
| Rewrite | replaces an implementation | separate task and decision |

## 1. Before touching code

1. **Name the problem** (smell, section 3; principle, `references/principles.md`) and the expected
   gain. Without both, do not refactor.
2. **Understand** the current behavior and set what is in and out of scope.
3. **Read the rules** in `AGENTS.md` (§4 structure, §7 boundaries). `docs/` is being reworked — treat
   it as non-normative (`AGENTS.md` §8). State the status of each document used. Without access to a
   rule, say so and do not invent it.
4. **Record the baseline** from the repository root, and note the test count:
   ```bash
   uv run ruff check .
   uv run ruff format --check .
   uv run pytest
   uv lock --check
   ```
   Report existing failures before changing anything, and keep their fix out of the refactoring.
5. **Check coverage** of the code in scope. If a behavior you will touch is untested, first write a
   characterization test (what the code does today, even if odd) in its own commit. Use the
   `lattinus-testing` skill.
6. **Map consumers** of every affected symbol across all workspace members: imports, strings,
   configs and dynamic registrations.

## 2. Invariants

A refactoring that breaks any of these is wrong, even with green tests.

**Behavior**
- Same outputs, errors, side effects, schemas, events and persisted formats.
- Do not change, remove or skip test assertions. Updating imports or paths after moving code is
  allowed.
- Report bugs you find; do not fix them in the same commit.

**Architecture** (`AGENTS.md` §4)
- Outside code imports a component only through its `__init__.py`.
- A component never imports another component; they meet through `models/contracts/`.
- `helpers/` knows the component's domain; `utils/` would work in any project.
- Code moves to shared `models/` or `utils/` only when a second component needs it.
- Dependency direction and component independence stay as the contract tests enforce.
- Shared policies live in a shared component, not repeated per component.
- The code still runs locally, without depending on a cloud topology.

**Security and operations** (`AGENTS.md` §7)
- No tokens in code or logs; signed URLs stay redacted.
- Preserve rate-limit-aware retries, verifiable checksums, auditable quarantine and existing
  observability.

## 3. Diagnosis

| Smell | Signal | Usual transformation |
|---|---|---|
| Duplicated code | same rule in 3+ places (or 2 that must change together) | Extract Function; move to the rule's owner |
| Long function | several responsibilities, comments separating blocks | Extract Function, Split Phase |
| Divergent change | unrelated changes hit the same module | Extract Module or Class |
| Shotgun surgery | one change needs edits in many files | Move Function, centralize the rule |
| Provider or engine conditionals | `if provider == ...` in core | Polymorphism or capabilities |
| Data clump | same parameters travel together | Introduce Parameter Object |
| Leaky abstraction | engine or infrastructure detail outside its adapter | Encapsulate behind the contract |
| Speculative abstraction, dead code | no real consumer | Inline or remove after confirming usage |

## 4. Risk level

| Level | Reach | Strategy |
|---|---|---|
| S | one file or component, no contract change | direct steps |
| M | one component, several files, one PR | step plan before executing |
| L | several members or a public contract (SDK, IF, EVT, schema, CLI, API) or an architecture decision | stop: hand it to `lattinus-architect`; it designs first, then split into S/M |

For approved L work: **Parallel Change** for contracts with consumers, **Branch by Abstraction** to
swap an internal implementation, **Strangler Fig** to replace a component gradually, **Mikado
Method** for tangled dependencies.

## 5. Execution

1. One kind of transformation per step, small enough to revert.
2. Run the affected member's tests after each step (`uv run --package lattinus-<member> pytest`).
3. Red step: revert and split it. Do not stack fixes.
4. Commits: `refactor(<scope>): <change>`. Move and edit a file in separate commits to keep history.
5. No features, bug fixes, dependency upgrades or unrelated reformatting in the same diff.

**Stop and ask** when information is missing, when documents contradict each other, when code
differs from the docs, or when an architecture decision appears (`AGENTS.md` §9).

## 6. Done when

- The four baseline commands pass, or only the recorded failures remain.
- No fewer tests and no weakened assertion.
- Consumers updated, no orphan references.
- The problem named in step 1 is solved, and readability, coupling, cohesion or complexity improved.
- Affected docs updated; no new architecture rule hidden in code.

If the gain did not materialize, discard the change and say why. "Do not refactor" is a valid
result.

## 7. Report

```markdown
## Refactoring: <title>
- **Problem → gain:**
- **Principle(s):**
- **Level:** S / M / L
- **Transformations:**
- **Files and contracts affected:**
- **Evidence:** commands, tests before → after
- **Rules consulted:** document · status
- **Out of scope / findings:** bugs, risks, next tasks
```
