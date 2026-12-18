#!/usr/bin/env python3
"""PreToolUse (Bash): block commands that violate Lattinus hard rules. Exit 2 = block."""
import json
import re
import sys

RULES = [
    (r"\b(pip|pip3)\s+install\b|python3?\s+-m\s+pip\s+install|\buv\s+pip\s+install\b",
     "Use `cd <module> && uv add <pkg>` then `uv sync --all-packages`. Never pip install."),
    (r"\buv\s+add\b[^|;&]*\b(boto3|botocore|minio|s3fs)\b",
     "Storage is SDK-only (ADR-001). boto3/MinIO/S3 clients are not allowed in modules."),
    (r"(>|>>|\btee\b|\bsed\s+-i\b|\bmv\b|\bcp\b|\brm\b)[^|;&]*\buv\.lock\b",
     "uv.lock is managed by uv. Use `uv add`/`uv remove`/`uv lock`."),
    (r"\bgit\s+push\b[^|;&]*(--force\b|-f\b)",
     "Force-push is blocked. Ask the user explicitly."),
    (r"\brm\s+-rf?\s+(/|~|\.\s|\*|\.git\b)",
     "Destructive delete blocked."),
    (r"(?<![\w.])\.env(?!\.example)(\.\w+)?\b",
     "Do not read .env files; use .env.example names only."),
]

def main() -> int:
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    cmd = data.get("tool_input", {}).get("command", "")
    for pattern, message in RULES:
        if re.search(pattern, cmd):
            print(f"BLOCKED by Lattinus guard: {message}", file=sys.stderr)
            return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())
