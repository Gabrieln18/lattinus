---
description: Add a dependency to a module the right way
argument-hint: "<module> <package>"
---

Parse $ARGUMENTS as <module> <package>. Run `cd <module> && uv add <package>`, then `uv sync --all-packages` at root and `uv lock --check`. Check the package against the excluded list in rules/01 and the SDK boundary (no boto3/minio). Report the result.
