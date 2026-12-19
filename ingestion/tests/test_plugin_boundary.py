"""Enforce the connector-plugin boundary by AST inspection.

Optional connector plugins and object-storage SDKs are a boundary concern: they
may only be imported by a provider adapter under ``connectors/``. Core and every
other layer must stay free of them. This mirrors the CI ``guards`` grep so the
same rule can be verified locally.
"""

from __future__ import annotations

import ast
import pathlib

import pytest

FORBIDDEN_ROOTS = frozenset(
    {
        # object storage — Ingestion never touches S3/MinIO directly
        "boto3",
        "botocore",
        "minio",
        # optional connector plugins — belong to a provider adapter only
        "eodag",
        "rio_cogeo",
        "stac_validator",
        "fsspec",
        "adlfs",
        "gcsfs",
    }
)

SRC_DIR = pathlib.Path(__file__).resolve().parents[1] / "src" / "lattinus_ingestion"


def _imported_roots(tree: ast.Module) -> set[str]:
    roots: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                roots.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.level == 0 and node.module:
                roots.add(node.module.split(".")[0])
    return roots


def test_plugins_are_imported_only_by_connectors():
    violations: list[str] = []
    for pyfile in sorted(SRC_DIR.rglob("*.py")):
        rel = pyfile.relative_to(SRC_DIR)
        importer = str(rel).replace("\\", "/").split("/", 1)[0]
        if importer == "connectors":
            continue
        tree = ast.parse(pyfile.read_text(encoding="utf-8"))
        for root in sorted(_imported_roots(tree) & FORBIDDEN_ROOTS):
            violations.append(f"{rel} imports '{root}' (outside connectors/)")
    if violations:
        pytest.fail("Connector-plugin boundary violations:\n" + "\n".join(violations))
