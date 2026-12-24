# Lattinus developer Hermes profile

This folder ships a ready-to-install [Hermes Agent](https://hermes-agent.nousresearch.com/docs/)
profiles so every developer gets the same AI tooling for the project: the same model defaults, the
same posture, and the same skills.

Two profiles ship here:

- `lattinus-architect` — designs module structure (Package by Component) and writes migration plans.
  It does not edit source.
- `lattinus-software-engineer` — implements approved designs: code, tests and behavior-preserving
  refactors; runs lint and tests; reads the Lattinus Notion for technical context.

Everything here is a **distribution**: a git-tracked, secret-free bundle of identity, config, skills
and, if ever needed, cron jobs and MCP servers. Your personal data never lives here.

## Install

Run from the repository root:

    hermes profile install ./.hermes/profiles/lattinus-architect --alias
    hermes profile install ./.hermes/profiles/lattinus-software-engineer --alias

- `--alias` creates a shell wrapper (e.g. `lattinus-architect`) to launch the profile directly.
- The install reads `distribution.yaml` from the profile folder. A git-URL install would need the
  manifest at the repository root, so this local path is the supported route.
- On first install Hermes generates `.env.EXAMPLE` from the declared environment variables. Copy it
  to `.env` inside your Hermes home and fill in your own key. **Never commit `.env`.**

## Update

    hermes profile update lattinus-architect

- Re-pulls from the recorded source and overwrites distribution-owned files: `SOUL.md`, `skills/`,
  `config.yaml` (preserved by default on update), `mcp.json`, `cron/`, `distribution.yaml`.
- Your `config.yaml` edits are kept unless you pass `--force-config`.
- The source is the path you installed from. If you move the repository, re-install.

## What is yours, not the repo's

`memories/`, `sessions/`, `.env`, `auth.json`, `logs/` and `workspace/` belong to each developer and
are never written by install or update. They are not tracked here.

## Layout

```
.hermes/
  README.md                         this file
  profiles/
    lattinus-architect/
      distribution.yaml             name, version, Hermes requirement, env vars
      SOUL.md                       agent identity and posture (designs, does not edit)
      config.yaml                   model and tools, no secrets
      skills/
        lattinus-refactor-pbc-module/SKILL.md
    lattinus-software-engineer/
      distribution.yaml             name, version, Hermes requirement, env vars
      SOUL.md                       agent identity and posture (implements)
      config.yaml                   model, tools and the Notion MCP server, no secrets
      skills/
        lattinus-refactoring/SKILL.md
        lattinus-testing/SKILL.md
```

## Notion context (software-engineer)

The `lattinus-software-engineer` profile reaches the Lattinus Notion through the `notion` MCP
server, declared under `mcp_servers` in its `config.yaml`. The connector uses OAuth, so the token is
per-profile (`mcp-tokens/`) and is never shipped. After install, authorize once:

    hermes mcp login notion

Run it from a fresh terminal so the interactive OAuth flow is not cut short. This is why the profile
ships `config.yaml` with the server entry instead of a separate `mcp.json`: Hermes reads MCP servers
from `config.yaml` → `mcp_servers`, and install copies `config.yaml`.

`cron/` is added only when the project has a scheduled task. `mcp.json` is not used here: each
profile's MCP servers are declared under `mcp_servers` in `config.yaml`, which install copies.
