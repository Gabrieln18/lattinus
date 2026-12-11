"""Storage boundary models: request and result of ``persist_bronze``.

The Ingestion layer never touches S3/MinIO
directly; it speaks only this contract.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Core Models
#
# File:         storage.py
# Description:  Defines the persist_bronze request and result models.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import Field, field_validator

from lattinus_ingestion.core.models.asset import AcquisitionMetadata
from lattinus_ingestion.core.models.base import ImmutableModel
from lattinus_ingestion.core.models.enums import (
    RETRYABLE_STORAGE_ERRORS,
    AssetTier,
    ContentFormat,
    Provider,
    StorageErrorCode,
)
from lattinus_ingestion.core.models.quality import ValidationReport


class PersistRequest(ImmutableModel):
    """Input of ``persist_bronze``.

    ``content_ref`` is a staging path or stream handle — the Ingestion layer
    passes a reference, not raw bytes, so the boundary stays streaming-friendly.
    """

    asset_id: UUID
    provider_asset_id: str | None = None
    idempotency_key: str
    provider: Provider
    acquired_at: datetime
    content_ref: str = Field(..., description="Staging path or stream handle of the content")
    content_type: str
    format: ContentFormat
    size_bytes: int = Field(..., ge=0)
    checksum: str = Field(..., description="SHA-256 hex digest of the content")
    metadata: AcquisitionMetadata
    correlation_id: str
    quality_report: ValidationReport | None = None

    @field_validator("acquired_at")
    @classmethod
    def _require_timezone_aware(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            raise ValueError("acquired_at must be timezone-aware (UTC)")
        return value


class PersistResult(ImmutableModel):
    """Output of ``persist_bronze``.

    On success, the Storage chooses URI/bucket/layout/versioning — the Ingestion
    layer treats ``storage_uri`` as opaque. On failure, ``error_code`` carries the
    IF-001 code and ``retryable`` derives from it.
    """

    success: bool
    storage_asset_id: str | None = None
    storage_uri: str | None = None
    tier: AssetTier | None = None
    written_at: datetime | None = None
    deduplicated: bool = False
    event_id: str | None = None
    error_code: StorageErrorCode | None = None
    error: str | None = None

    @property
    def retryable(self) -> bool:
        """True when the failure code is retryable per IF-001 (else non-retryable)."""
        return self.error_code in RETRYABLE_STORAGE_ERRORS

    @classmethod
    def ok(
        cls,
        *,
        storage_asset_id: str,
        storage_uri: str,
        written_at: datetime,
        event_id: str,
        deduplicated: bool = False,
    ) -> PersistResult:
        """Build a successful result (tier is always ``bronze``)."""
        return cls(
            success=True,
            storage_asset_id=storage_asset_id,
            storage_uri=storage_uri,
            tier=AssetTier.BRONZE,
            written_at=written_at,
            deduplicated=deduplicated,
            event_id=event_id,
        )

    @classmethod
    def fail(cls, *, error_code: StorageErrorCode, error: str | None = None) -> PersistResult:
        """Build a failed result carrying an IF-001 error code."""
        return cls(success=False, error_code=error_code, error=error)
