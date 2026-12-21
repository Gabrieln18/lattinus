"""The staged artifact: the subject handed to the quality gate.

Once an asset's bytes are on disk, everything the gate needs to judge it lives
in one place: where the content is staged, its SHA-256 checksum, and the
acquisition metadata composed during staging. Bundling the three into a single
contract value keeps the validator independent of the runtime that produced
them.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Core Models
#
# File:         artifact.py
# Description:  Defines the staged-artifact value handed to the quality gate.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

from pydantic import Field, field_validator

from lattinus_ingestion.core.models.asset import AcquisitionMetadata
from lattinus_ingestion.core.models.base import ImmutableModel


class StagedArtifact(ImmutableModel):
    """A staged asset awaiting validation.

    ``staging_path`` is the local file holding the content; ``checksum`` is its
    SHA-256 digest as computed by staging. ``metadata`` is the acquisition
    record (mutable, its ``state`` advances through the lifecycle).
    """

    metadata: AcquisitionMetadata = Field(..., description="Acquisition record of the asset")
    staging_path: str = Field(..., description="Local path holding the staged content")
    checksum: str = Field(..., description="SHA-256 hex digest of the staged content")

    @field_validator("checksum")
    @classmethod
    def _validate_sha256_hex(cls, value: str) -> str:
        if len(value) != 64 or any(c not in "0123456789abcdef" for c in value):
            raise ValueError("checksum must be a lowercase SHA-256 hex digest (64 chars)")
        return value


__all__ = ["StagedArtifact"]
