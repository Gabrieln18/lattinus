"""Enforce the import-direction matrix by AST inspection.

The dependency graph is acyclic and points inward: ``core`` imports nothing
internal. This test fails on any forbidden internal import
or any relative import.

Matrix (row = importer, allowed columns):

    core             -> (nothing)
    connectors       -> core
    catalog          -> core
    storage_adapter  -> core
    runtime          -> core, connectors, catalog, storage_adapter
    orchestration    -> core, runtime
    interfaces       -> core, runtime
"""

from __future__ import annotations

import ast
import pathlib

import pytest

ALLOWED_IMPORTS: dict[str, set[str]] = {
    "core": set(),
    "connectors": {"core"},
    "catalog": {"core"},
    "storage_adapter": {"core"},
    "runtime": {"core", "connectors", "catalog", "storage_adapter"},
    "orchestration": {"core", "runtime"},
    "interfaces": {"core", "runtime"},
}

SRC_DIR = pathlib.Path(__file__).resolve().parents[1] / "src" / "lattinus_ingestion"


def _top_level(relpath: pathlib.Path) -> str:
    return str(relpath).replace("\\", "/").split("/", 1)[0]


def _internal_imports(tree: ast.Module) -> list[str]:
    found: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.startswith("lattinus_ingestion."):
                    found.append(alias.name.split(".")[1])
        elif (
            isinstance(node, ast.ImportFrom)
            and node.module
            and node.module.startswith("lattinus_ingestion.")
        ):
            found.append(node.module.split(".")[1])
    return found


def _relative_imports(tree: ast.Module) -> list[tuple[int, str]]:
    relatives: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.level:
            relatives.append((node.level, node.module or ""))
    return relatives


def test_import_matrix_enforcement():
    violations: list[str] = []
    for pyfile in sorted(SRC_DIR.rglob("*.py")):
        rel = pyfile.relative_to(SRC_DIR)
        importer = _top_level(rel)
        allowed = ALLOWED_IMPORTS.get(importer, set())
        tree = ast.parse(pyfile.read_text(encoding="utf-8"))
        for target in _internal_imports(tree):
            if target != importer and target not in allowed:
                violations.append(
                    f"FORBIDDEN IMPORT: {rel} imports {target} (allowed={sorted(allowed)})"
                )
        for level, module in _relative_imports(tree):
            violations.append(f"RELATIVE IMPORT: {rel} level={level} '{module}'")
    if violations:
        pytest.fail("Import matrix violations:\n" + "\n".join(violations))


def test_core_imports_nothing_internal():
    for pyfile in sorted((SRC_DIR / "core").rglob("*.py")):
        tree = ast.parse(pyfile.read_text(encoding="utf-8"))
        non_self = [i for i in _internal_imports(tree) if i != "core"]
        if non_self:
            pytest.fail(f"core module {pyfile.name} imports internal packages: {non_self}")
