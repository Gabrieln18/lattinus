"""Discovery boundary models: raw provider hits and canonical discovery records.

These two models split one pipeline step in two:

- ``DiscoveryItem`` is what a connector's ``discover`` returns: a light, typed
  view of a provider hit, still carrying the provider's native metadata.
- ``DiscoveredAsset`` is what ``map_metadata`` produces: the canonical record of
  an acquisition, with deterministic identity and the provider vocabulary fully
  resolved. It intentionally stops before staging/storage: the checksum, size,
  ``run_id``/``correlation_id`` and ``state`` are attached later, once the asset
  is staged, because they do not exist at discovery time.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Core Models
#
# File:         discovery.py
# Description:  Discovery-boundary models (DiscoveryItem, DiscoveredAsset).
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
from lattinus_ingestion.core.models.enums import ContentFormat, Provider
from lattinus_ingestion.core.models.spatial import SpatialRef

BBox = tuple[float, float, float, float]


class DiscoveryItem(LattinusModel):
    """A single provider hit, typed but not yet canonicalized.

    Still provider-shaped: ``provider_metadata_raw`` preserves the untransformed
    record for audit/reproducibility. ``acquired_at`` is normalized to UTC by the
    connector so downstream identity stays stable across providers.
    """

    provider_asset_id: str | None = Field(
        default=None,
        description="External identity at the provider; None if the provider supplies none",
    )
    product: str = Field(..., description="Product type at the provider (e.g. S2_MSI_L2A)")
    acquired_at: datetime = Field(..., description="UTC timestamp of sensor acquisition")
    source_uri: str = Field(..., description="Source URI/link at the provider")
    bbox: BBox | None = Field(
        default=None, description="WGS84 extent (lon_min,lat_min,lon_max,lat_max)"
    )
    cloud_cover_pct: float | None = Field(
        default=None, ge=0.0, le=100.0, description="Cloud cover percentage (0-100); None if N/A"
    )
    format: ContentFormat | None = Field(default=None, description="Best-effort canonical format")
    collection: str | None = Field(
        default=None, description="Collection/dataset name at the provider"
    )
    provider_metadata_raw: dict[str, Any] = Field(
        default_factory=dict, description="Exact untransformed provider metadata"
    )

    @field_validator("acquired_at")
    @classmethod
    def _require_timezone_aware(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            raise ValueError("acquired_at must be timezone-aware (UTC)")
        return value


class DiscoveredAsset(ImmutableModel):
    """Canonical record of an acquisition, before staging/storage.

    This is the deterministic, reproducible identity of the asset plus its
    provider-resolved metadata. Runtime and the quality gate append the
    staging-specific fields (checksum, size, ``state``, ``run_id``,
    ``correlation_id``) to build the full acquisition record.
    """

    asset_id: UUID = Field(..., description="Deterministic internal identity (UUIDv5)")
    idempotency_key: str = Field(..., description="Idempotency key of the acquisition operation")
    provider: Provider = Field(..., description="Canonical provider name")
    provider_asset_id: str | None = Field(
        default=None, description="External identity at the provider"
    )
    product: str = Field(..., description="Product type (e.g. S2_MSI_L2A)")
    acquired_at: datetime = Field(..., description="UTC timestamp of sensor acquisition")
    source_uri: str = Field(..., description="Source URI at the provider")
    format: ContentFormat | None = Field(default=None, description="Canonical asset format")
    spatial_ref: SpatialRef | None = Field(
        default=None, description="Spatial reference block, if any"
    )
    cloud_cover_pct: float | None = Field(
        default=None, ge=0.0, le=100.0, description="Cloud cover (0-100)"
    )
    collection: str | None = Field(
        default=None, description="Collection/dataset name at the provider"
    )
    processing_time: datetime | None = Field(
        default=None, description="UTC timestamp of provider-side processing, if any"
    )
    tags: dict[str, str] = Field(default_factory=dict, description="Additional normalized metadata")
    provider_metadata_raw: dict[str, Any] = Field(
        default_factory=dict,
        description="Exact untransformed provider metadata (audit/reproducibility)",
    )

    @field_validator("idempotency_key")
    @classmethod
    def _validate_sha256_hex(cls, value: str) -> str:
        if len(value) != 64 or any(c not in "0123456789abcdef" for c in value):
            raise ValueError("idempotency_key must be a lowercase SHA-256 hex digest (64 chars)")
        return value

    @field_validator("acquired_at", "processing_time")
    @classmethod
    def _require_timezone_aware(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.tzinfo is None:
            raise ValueError("datetime must be timezone-aware (UTC)")
        return value


__all__ = ["BBox", "DiscoveredAsset", "DiscoveryItem"]
