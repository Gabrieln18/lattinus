"""Auditable quarantine for assets rejected by the quality gate.

A rejected asset never reaches Bronze, but it does not vanish either: the gate's
verdict, the reason, the checksum and the staged bytes are retained together so
the rejection can be reviewed. Retention is defined and explicit — the payload
and its report stay on disk until a human reviews the quarantine directory.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Catalog Quality
#
# File:         quarantine.py
# Description:  Defines the auditable quarantine store and its record.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

import dataclasses
import pathlib
import shutil
from datetime import UTC, datetime
from uuid import UUID

from pydantic import Field

from lattinus_ingestion.core.models.artifact import StagedArtifact
from lattinus_ingestion.core.models.base import ImmutableModel
from lattinus_ingestion.core.models.enums import Provider
from lattinus_ingestion.core.models.quality import ValidationReport


class QuarantineRecord(ImmutableModel):
    """Auditable record of one quarantined asset.

    Fixes the reason, the full verdict report, the checksum and where the
    content was retained, so a review can reconstruct why the asset was refused.
    """

    asset_id: UUID = Field(..., description="Deterministic internal identity")
    provider: Provider = Field(..., description="Canonical provider name")
    provider_asset_id: str | None = Field(default=None, description="External identity")
    reason: str = Field(..., description="Joined messages of the blocking failures")
    checksum: str = Field(..., description="SHA-256 hex digest of the staged content")
    retained_at: datetime = Field(..., description="UTC timestamp the record was written")
    artifact_path: str | None = Field(
        default=None, description="Where the content was retained; None if it was gone"
    )
    report: ValidationReport = Field(..., description="Full quality-gate verdict")


@dataclasses.dataclass(frozen=True)
class QuarantineStore:
    """Filesystem quarantine: one directory per asset under ``root``.

    Each directory holds the retained payload (when still present) and a
    ``report.json`` with the :class:`QuarantineRecord`.
    """

    root: pathlib.Path

    @classmethod
    def at(cls, root: str | pathlib.Path) -> QuarantineStore:
        """Build a store rooted at *root* (not created until first record)."""
        return cls(root=pathlib.Path(root))

    def record(self, artifact: StagedArtifact, report: ValidationReport) -> QuarantineRecord:
        """Retain *artifact* and its *report*; return the audit record."""
        directory = self.root / str(artifact.metadata.asset_id)
        directory.mkdir(parents=True, exist_ok=True)

        source = pathlib.Path(artifact.staging_path)
        retained_path: str | None = None
        if source.is_file():
            destination = directory / source.name
            shutil.copy2(source, destination)
            retained_path = str(destination)

        reason = "; ".join(check.message for check in report.blocking_failures) or "rejected"
        audit = QuarantineRecord(
            asset_id=artifact.metadata.asset_id,
            provider=artifact.metadata.provider,
            provider_asset_id=artifact.metadata.provider_asset_id,
            reason=reason,
            checksum=artifact.checksum,
            retained_at=datetime.now(UTC),
            artifact_path=retained_path,
            report=report,
        )
        (directory / "report.json").write_text(audit.model_dump_json(indent=2), encoding="utf-8")
        return audit


__all__ = ["QuarantineRecord", "QuarantineStore"]
