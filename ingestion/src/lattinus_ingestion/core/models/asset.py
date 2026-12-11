"""Acquisition metadata and asset identity models."""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Core Models
#
# File:         asset.py
# Description:  Defines the shared data models and vocabulary of Data Ingestion.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import Field, field_validator

from lattinus_ingestion.core.models.base import ImmutableModel, LattinusModel
from lattinus_ingestion.core.models.enums import AssetState, ContentFormat, Provider
from lattinus_ingestion.core.models.spatial import SpatialRef


class AssetIdentity(ImmutableModel):
    """Immutable identity triple of an asset.

    - ``provider_asset_id``: external identity, preserved without destructive
      normalization (may be ``None`` when the provider supplies none).
    - ``asset_id``: deterministic internal identity (UUIDv5).
    - ``idempotency_key``: SHA-256 of the acquisition operation.
    """

    asset_id: UUID
    idempotency_key: str
    provider_asset_id: str | None = None

    @field_validator("idempotency_key")
    @classmethod
    def _validate_sha256_hex(cls, value: str) -> str:
        if len(value) != 64 or any(c not in "0123456789abcdef" for c in value):
            raise ValueError("idempotency_key must be a lowercase SHA-256 hex digest (64 chars)")
        return value


class AcquisitionMetadata(LattinusModel):
    """Internal record that accompanies each asset from discovery to publication.

    Field groups follow data-contracts: required, conditional,
    optional. Identity fields ``run_id``/``correlation_id``.
    """

    # --- Identity / required ---
    asset_id: UUID = Field(..., description="Deterministic internal identity")
    idempotency_key: str = Field(..., description="Idempotency key of the acquisition operation")
    provider: Provider = Field(..., description="Canonical provider name")
    provider_asset_id: str | None = Field(
        default=None,
        description="External identity at the provider; None if the provider supplies none",
    )
    product: str = Field(..., description="Product type (e.g. MSIL2A)")
    acquired_at: datetime = Field(..., description="UTC timestamp of sensor acquisition")
    ingested_at: datetime = Field(..., description="UTC timestamp when ingestion started")
    storage_checksum: str = Field(..., description="SHA-256 hex digest of the persisted content")
    source_uri: str = Field(..., description="Source URI at the provider")
    state: AssetState = Field(
        default=AssetState.DISCOVERED, description="Current operational state"
    )
    run_id: str = Field(..., description="Identifier of the executing run")
    correlation_id: str = Field(
        ..., description="End-to-end tracing identifier"
    )

    # --- Conditional ---
    format: ContentFormat | None = Field(default=None, description="Canonical asset format")
    size_bytes: int | None = Field(
        default=None, ge=0, description="Total size in bytes (after staging)"
    )
    spatial_ref: SpatialRef | None = Field(
        default=None,
        description="Spatial reference block; required when the asset contains spatial data",
    )

    # --- Optional ---
    processing_time: datetime | None = Field(
        default=None,
        description="UTC timestamp of provider-side processing (distinct from acquired_at)",
    )
    cloud_cover_pct: float | None = Field(
        default=None, ge=0.0, le=100.0, description="Cloud cover percentage (0-100); None if N/A"
    )
    lineage_refs: list[str] = Field(
        default_factory=list, description="asset_id strings of upstream source assets"
    )
    collection: str | None = Field(
        default=None, description="Collection or dataset name at the provider"
    )
    tags: dict[str, str] = Field(
        default_factory=dict,
        description="Additional normalized metadata (free-form, per connector)",
    )
    provider_metadata_raw: dict[str, Any] = Field(
        default_factory=dict,
        description="Exact untransformed provider metadata (audit/reproducibility)",
    )

    @field_validator("acquired_at", "ingested_at", "processing_time")
    @classmethod
    def _require_timezone_aware(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.tzinfo is None:
            raise ValueError("datetime must be timezone-aware (UTC)")
        return value
