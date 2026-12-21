"""The quality gate: runs the boundary checks and returns the verdict report.

``QualityGateValidator`` is the concrete implementation of the core
``ValidatorProtocol``. It runs the minimum gates in a fixed order, assembles the
immutable :class:`ValidationReport` (whose ``passed``/``retryable`` are derived)
and logs the outcome. Content-level knowledge that the generic checks cannot own
is delegated to an optional ``ContentInspector``.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Catalog Quality
#
# File:         validator.py
# Description:  Implements the quality gate over the staged artifact.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

from datetime import UTC, datetime

import structlog

from lattinus_ingestion.catalog.quality.checks import (
    ContentInspector,
    check_checksum,
    check_cloud_cover,
    check_format,
    check_minimal_metadata,
    check_size_limits,
)
from lattinus_ingestion.core.config import Settings
from lattinus_ingestion.core.models.artifact import StagedArtifact
from lattinus_ingestion.core.models.enums import CheckSeverity, CheckStatus, QualityGate
from lattinus_ingestion.core.models.quality import QualityCheckResult, ValidationReport

log = structlog.get_logger("lattinus_ingestion.catalog.quality.validator")


class QualityGateValidator:
    """Runs the boundary quality gates over a staged artifact.

    The checks are the minimum set fixed by the boundary decision: checksum
    integrity, format/content type, required variables, minimal metadata, cloud
    cover and size limits. A ``block`` failure stops the asset; the report's
    ``retryable`` decides between retrying and quarantine.
    """

    def __init__(
        self,
        *,
        settings: Settings | None = None,
        content_inspector: ContentInspector | None = None,
    ) -> None:
        self._settings = settings if settings is not None else Settings()
        self._inspector = content_inspector

    @property
    def settings(self) -> Settings:
        """Configuration in effect for this gate."""
        return self._settings

    def validate(self, artifact: StagedArtifact) -> ValidationReport:
        """Run every gate over *artifact* and return the immutable report."""
        checks = [
            check_checksum(artifact),
            check_format(artifact, accepted_formats=tuple(self._settings.accepted_formats)),
            self._check_required_variables(artifact),
            check_minimal_metadata(artifact),
            check_cloud_cover(artifact, max_cloud_cover_pct=self._settings.max_cloud_cover_pct),
            check_size_limits(
                artifact,
                min_bytes=self._settings.min_asset_size_bytes,
                max_bytes=self._settings.max_asset_size_bytes,
            ),
        ]
        report = ValidationReport(
            asset_id=artifact.metadata.asset_id,
            generated_at=datetime.now(UTC),
            checks=checks,
        )
        log.info(
            "quality.gate.evaluated",
            asset_id=str(artifact.metadata.asset_id),
            provider=artifact.metadata.provider.value,
            passed=report.passed,
            retryable=report.retryable,
            failures=len(report.blocking_failures),
        )
        return report

    def _check_required_variables(self, artifact: StagedArtifact) -> QualityCheckResult:
        if self._inspector is None:
            return QualityCheckResult(
                gate=QualityGate.REQUIRED_VARIABLES,
                severity=CheckSeverity.WARN,
                status=CheckStatus.SKIPPED,
                message="no format-specific variable probe configured",
            )
        return self._inspector.inspect(artifact)


__all__ = ["QualityGateValidator"]
