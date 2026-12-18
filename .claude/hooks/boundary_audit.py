#!/usr/bin/env python3
"""PostToolUse: flag SDK-boundary violations in ingestion/ code. Exit 2 feeds the message back to Claude."""
import json
import re
import sys

FORBIDDEN = [
    (r"^\s*(import|from)\s+(boto3|botocore|minio|s3fs)\b", "direct S3/MinIO client (use the Lattinus SDK)"),
]
PROVIDER_IN_CORE = [
    (r"sentinel", "provider-specific (Sentinel) logic inside core/ — move to connectors/"),
]

def main() -> int:
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    path = data.get("tool_input", {}).get("file_path", "") or ""
    if "ingestion/" not in path or not path.endswith(".py"):
        return 0
    try:
        text = open(path, encoding="utf-8").read()
    except OSError:
        return 0
    problems = []
    for pattern, msg in FORBIDDEN:
        if re.search(pattern, text, re.M):
            problems.append(msg)
    if "/core/" in path:
        for pattern, msg in PROVIDER_IN_CORE:
            if re.search(pattern, text, re.I):
                problems.append(msg)
    if problems:
        print("Boundary audit (ADR-001): " + "; ".join(problems), file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())
