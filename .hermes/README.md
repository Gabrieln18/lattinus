# Lattinus developer Hermes profile

This folder ships a ready-to-install [Hermes Agent](https://hermes-agent.nousresearch.com/docs/)
profile so every developer gets the same AI tooling for the project: the same model defaults, the
same posture, and the same skills (notably `lattinus-refactor-pbc-module`).

Everything here is a **distribution**: a git-tracked, secret-free bundle of identity, config, skills
and, if ever needed, cron jobs and MCP servers. Your personal data never lives here.

## Install

Run from the repository root:

    hermes profile install ./.hermes/profiles/lattinus-architect --alias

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
      SOUL.md                       agent identity and posture
      config.yaml                   model and tools, no secrets
      skills/
        lattinus-refactor-pbc-module/SKILL.md
```

`mcp.json` and `cron/` are added only when the project actually has an MCP server or a scheduled
task. Do not create them empty.
