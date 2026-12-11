"""Minimal lineage edge recorded on each asset state transition.

The Ingestion lineage ends at Bronze; analytic transformations (Silver/Gold) are out of scope.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Core Models
#
# File:         lineage.py
# Description:  Defines the minimal lineage edge model.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import field_validator

from lattinus_ingestion.core.models.base import ImmutableModel
from lattinus_ingestion.core.models.enums import AssetState


class LineageEdge(ImmutableModel):
    """A single provenance edge: a state transition of one asset.

    ``source_asset_id`` is ``None`` for the provider-source root (the edge that
    creates the ``DISCOVERED`` node).
    """

    source_asset_id: UUID | None = None
    target_asset_id: UUID
    from_state: AssetState
    to_state: AssetState
    run_id: str
    trigger: str
    checksum: str | None = None
    occurred_at: datetime

    @field_validator("occurred_at")
    @classmethod
    def _require_timezone_aware(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            raise ValueError("occurred_at must be timezone-aware (UTC)")
        return value
