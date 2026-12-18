#!/usr/bin/env bash
# SessionStart: print a short project status. Never fails the session.
cd "${CLAUDE_PROJECT_DIR:-.}" 2>/dev/null || exit 0
echo "Lattinus session context:"
[ -f .python-version ] && echo "- Python pin: $(cat .python-version)"
if [ -f pyproject.toml ]; then
  members=$(grep -A3 'tool.uv.workspace' pyproject.toml | grep members | sed 's/members *= *//')
  echo "- Workspace members: ${members:-unknown}"
fi
command -v git >/dev/null 2>&1 && echo "- Branch: $(git branch --show-current 2>/dev/null)" \
  && echo "- Uncommitted files: $(git status --porcelain 2>/dev/null | wc -l | tr -d ' ')"
echo "- Reminder: uv only (no pip), SDK-only storage, one milestone at a time."
exit 0
