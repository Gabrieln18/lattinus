#!/usr/bin/env python3
"""PreToolUse (Edit/Write): protect lockfile, secrets and root dependency policy. Exit 2 = block."""
import json
import os
import sys

def main() -> int:
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    ti = data.get("tool_input", {})
    path = ti.get("file_path", "") or ""
    base = os.path.basename(path)
    if base == "uv.lock":
        print("BLOCKED: uv.lock is generated. Use uv commands.", file=sys.stderr)
        return 2
    if base == ".env" or base.startswith(".env.") and base != ".env.example":
        print("BLOCKED: do not write real env files. Edit .env.example with names only.", file=sys.stderr)
        return 2
    content = ti.get("content", "") or ti.get("new_string", "") or ""
    # Root pyproject must not carry module dependencies.
    if path.endswith("pyproject.toml") and os.path.dirname(os.path.relpath(path)) in ("", "."):
        if "dependencies = [" in content and "dependency-groups" not in content.split("dependencies = [")[0][-40:]:
            print("WARNING: root pyproject.toml should not hold module dependencies.", file=sys.stderr)
    return 0

if __name__ == "__main__":
    sys.exit(main())
