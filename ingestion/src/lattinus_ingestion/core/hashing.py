"""Content hashing helpers shared by staging and the quality gate.

The SHA-256 digest of a file is the integrity primitive of the layer: staging
computes it when it writes the bytes, and the quality gate recomputes it to
prove the staged content still matches. Keeping the one implementation in
``core`` lets both boundaries use it without depending on each other.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Core
#
# File:         hashing.py
# Description:  Defines the content-hashing primitive of the layer.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

import hashlib
import pathlib

_CHUNK_SIZE = 1024 * 1024


def sha256_file(path: pathlib.Path) -> str:
    """Return the SHA-256 hex digest of a file, read in bounded chunks."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(_CHUNK_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest()


__all__ = ["sha256_file"]
