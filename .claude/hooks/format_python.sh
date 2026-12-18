#!/usr/bin/env bash
# PostToolUse: run Ruff on the edited Python file. Non-blocking.
input=$(cat)
file=$(printf '%s' "$input" | python3 -c 'import sys,json
try:
    d=json.load(sys.stdin); print(d.get("tool_input",{}).get("file_path",""))
except Exception:
    print("")')
case "$file" in
  *.py)
    if command -v uv >/dev/null 2>&1; then
      cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
      uv run --quiet ruff check --fix --quiet "$file" >&2 2>/dev/null || true
      uv run --quiet ruff format --quiet "$file" >&2 2>/dev/null || true
    fi
    ;;
esac
exit 0
