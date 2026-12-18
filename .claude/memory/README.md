# Memory — inherited know-how (versioned)

Official, team-shared memory for the Lattinus `.claude/` setup. It holds know-how that outlives a
single session and is reviewed like any other artifact.

## Layers
| Layer | Where | Role |
|---|---|---|
| Automatic | `~/.claude/projects/<project>/memory/` | Local scratch, not versioned |
| Per agent | `.claude/agent-memory/<agent>/` | Each subagent's own learning |
| Official | `.claude/memory/` (this folder) | Inherited know-how, versioned |

## Files
| File | Holds | Consult when |
|---|---|---|
| `decisions.md` | Pointers to ADR/IF/ARQ decisions (ID + one line) | Before proposing architecture or changing a contract |
| `patterns.md` | Approved code patterns (what we do repeatedly) | Before writing code in a new module |
| `communication.md` | Communication preferences per profile | Before writing docs, PRs or replies |

## Promotion (local → official)
Nothing enters this folder silently. The agent proposes the change **as a diff** and a human approves
it before commit. Promote only what is (a) stable, (b) reusable across modules, and (c) not already an ADR.

## Curation
- Delete an entry when it is superseded, obsolete, or proven wrong.
- A large or normative decision lives in an **ADR/RFC**; here keep only the pointer — never duplicate it.
- When an ADR changes, update its pointer here in the same PR.
