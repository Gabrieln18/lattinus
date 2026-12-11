"""Event emitted after an asset is atomically persisted in Bronze.

(event ``asset.bronze.persisted``, payload, semantics). The
event is emitted by the Storage only after an atomic write; consumers must be
idempotent by ``event_id`` and ``asset_id``.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Core Models
#
# File:         event.py
# Description:  Defines the asset.bronze.persisted event payload.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import field_validator

from lattinus_ingestion.core.models.base import ImmutableModel
from lattinus_ingestion.core.models.enums import AssetTier, Provider

EVENT_TYPE = "asset.bronze.persisted"
SCHEMA_VERSION = "1.0"


class AssetBronzePersistedEvent(ImmutableModel):
    """Payload of ``asset.bronze.persisted``."""

    event_id: str
    event_type: Literal["asset.bronze.persisted"] = "asset.bronze.persisted"
    schema_version: str = SCHEMA_VERSION
    occurred_at: datetime
    producer: str = "storage"
    asset_id: UUID
    provider_asset_id: str | None = None
    idempotency_key: str
    storage_asset_id: str
    storage_uri: str
    tier: AssetTier = AssetTier.BRONZE
    provider: Provider
    correlation_id: str

    @field_validator("occurred_at")
    @classmethod
    def _require_timezone_aware(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            raise ValueError("occurred_at must be timezone-aware (UTC)")
        return value

    @field_validator("tier")
    @classmethod
    def _bronze_only(cls, value: AssetTier) -> AssetTier:
        if value is not AssetTier.BRONZE:
            raise ValueError("asset.bronze.persisted events carry tier=bronze only")
        return value
