"""Staging area for downloaded provider content.

The staging area owns the on-disk layout of raw bytes between transfer and
persistence: a run-scoped root, one directory per asset, and a checksum helper
used for deduplication. It knows nothing about providers or storage — a staging
path is a local file path, and a checksum is a SHA-256 digest.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Runtime
#
# File:         staging.py
# Description:  Defines the run-scoped staging layout and its checksum helper.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

import dataclasses
import hashlib
import pathlib
import shutil
from uuid import UUID

_CHUNK_SIZE = 1024 * 1024


def sha256_file(path: pathlib.Path) -> str:
    """Return the SHA-256 hex digest of a file, read in bounded chunks."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(_CHUNK_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _safe_name(name: str) -> str:
    """Reduce a provider-supplied name to a single, safe path component."""
    candidate = pathlib.PurePosixPath(name.replace("\\", "/")).name
    return candidate or "payload"


@dataclasses.dataclass(frozen=True)
class StagingArea:
    """Run-scoped staging layout: one directory per asset under ``root``."""

    root: pathlib.Path

    @classmethod
    def at(cls, root: str | pathlib.Path) -> StagingArea:
        """Build a staging area rooted at *root* (not created until first write)."""
        return cls(root=pathlib.Path(root))

    def directory_for(self, asset_id: UUID | str) -> pathlib.Path:
        """Return the per-asset staging directory."""
        return self.root / str(asset_id)

    def file_for(self, asset_id: UUID | str, filename: str = "payload") -> pathlib.Path:
        """Return the staging path for one file of an asset."""
        return self.directory_for(asset_id) / _safe_name(filename)

    def is_staged(self, path: str | pathlib.Path) -> bool:
        """Return ``True`` when a regular file already exists at *path*."""
        return pathlib.Path(path).is_file()

    def verify(self, path: str | pathlib.Path, expected_checksum: str) -> bool:
        """Return ``True`` when *path* exists and matches *expected_checksum*."""
        candidate = pathlib.Path(path)
        return candidate.is_file() and sha256_file(candidate) == expected_checksum

    def remove(self, path: str | pathlib.Path) -> None:
        """Remove a staged file or asset directory, if present."""
        candidate = pathlib.Path(path)
        if candidate.is_dir():
            shutil.rmtree(candidate)
        elif candidate.exists():
            candidate.unlink()

    def clear(self) -> None:
        """Remove the whole staging root, if present."""
        if self.root.exists():
            shutil.rmtree(self.root)


__all__ = ["StagingArea", "sha256_file"]
