"""The runtime must stay free of any orchestration framework.

The separation between the cycle (``runtime``) and its scheduling
(``orchestration``) is the point of this milestone: if an orchestration framework
leaks into the runtime, the two collapse into one. This guard fails the build on
any ``prefect`` import under ``runtime/``.
"""

from __future__ import annotations

import ast
import pathlib

SRC = pathlib.Path(__file__).resolve().parents[1] / "src" / "lattinus_ingestion"
RUNTIME_DIR = SRC / "runtime"
ORCHESTRATION_DIR = SRC / "orchestration"

FORBIDDEN = {"prefect"}


def _import_roots(tree: ast.Module) -> set[str]:
    roots: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            roots.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            roots.add(node.module.split(".")[0])
    return roots


def test_runtime_does_not_import_prefect() -> None:
    offenders = [
        f"{path.name}: {sorted(_import_roots(ast.parse(path.read_text('utf-8'))) & FORBIDDEN)}"
        for path in sorted(RUNTIME_DIR.rglob("*.py"))
        if _import_roots(ast.parse(path.read_text("utf-8"))) & FORBIDDEN
    ]
    assert not offenders, "runtime must stay framework-agnostic: " + "; ".join(offenders)


def test_prefect_enters_only_via_orchestration() -> None:
    found = any(
        "prefect" in _import_roots(ast.parse(path.read_text("utf-8")))
        for path in sorted(ORCHESTRATION_DIR.rglob("*.py"))
    )
    assert found, "the orchestration boundary should be where prefect enters"
