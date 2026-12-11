"""Quality gate report produced before persistence.

Principle: fail loud — a ``block`` failure stops the asset and no rejected byte reaches Bronze.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Core Models
#
# File:         quality.py
# Description:  Defines the quality gate report models.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import Field, field_validator

from lattinus_ingestion.core.models.base import ImmutableModel
from lattinus_ingestion.core.models.enums import CheckSeverity, CheckStatus, QualityGate


class QualityCheckResult(ImmutableModel):
    """Outcome of a single quality check within a gate."""

    gate: QualityGate
    severity: CheckSeverity
    status: CheckStatus
    message: str = ""
    retryable: bool = False

    @property
    def blocking(self) -> bool:
        """True when a ``block`` check failed — the asset must not be persisted."""
        return self.severity is CheckSeverity.BLOCK and self.status is CheckStatus.FAIL


class ValidationReport(ImmutableModel):
    """Immutable verdict over the quality gates of one asset.

    ``passed`` is True only when no blocking check failed. ``retryable`` is True
    only when every blocking failure is retryable (retryable →
    ``RETRYING``; definitive or invalid → ``QUARANTINED``).
    """

    asset_id: UUID
    generated_at: datetime
    checks: list[QualityCheckResult] = Field(default_factory=list)

    @field_validator("generated_at")
    @classmethod
    def _require_timezone_aware(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            raise ValueError("generated_at must be timezone-aware (UTC)")
        return value

    @property
    def blocking_failures(self) -> list[QualityCheckResult]:
        """Blocking checks that failed."""
        return [check for check in self.checks if check.blocking]

    @property
    def passed(self) -> bool:
        """True when no blocking check failed."""
        return not self.blocking_failures

    @property
    def retryable(self) -> bool:
        """True when the report failed but every blocking failure is retryable."""
        failures = self.blocking_failures
        return bool(failures) and all(check.retryable for check in failures)
