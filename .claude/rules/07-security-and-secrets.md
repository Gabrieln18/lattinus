# Security & Secrets

- Credentials (Copernicus, cloud, SDK tokens) come from env vars, vault or secret manager. Never hard-code,
  log, print, commit, or paste into docs/tests.
- Do not read `.env*` or `secrets/` files. Provide `.env.example` with variable **names** only.
- Redact tokens in logs and error messages; log identifiers, not secrets.
- Do not add dependencies without need; prefer well-maintained packages and pin via `uv.lock`.
- Validate external input (provider responses, filenames, URLs) at the boundary; treat downloads as untrusted
  until the Quality Gate passes.
- Never use destructive shell commands (`rm -rf`, force-push) without explicit user instruction.
