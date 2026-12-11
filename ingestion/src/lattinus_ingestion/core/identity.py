"""Asset identity: deterministic ``asset_id`` (UUIDv5) and ``idempotency_key``.

The canonical serialization is versioned; ``IDENTITY_REVISION`` is the
version carried in the ``asset_id`` preimage.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Core
#
# File:         identity.py
# Description:  Derives deterministic asset identity and idempotency keys.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

import hashlib
import uuid
from datetime import UTC, datetime

# Bootstrap namespace (premise A-dc-05). The definitive value is registered in
# Changing it is an identity-version migration, not a code tweak.
NAMESPACE_UUID = uuid.UUID("27dfe9f1-4c8f-45a6-9da7-e3e1e6b3c4a2")

# Version of the canonical serialization.
IDENTITY_REVISION = 1


def generate_asset_id(
    provider: str,
    provider_asset_id: str | None,
    product: str,
    acquired_at: datetime,
    spatial_extent: str,
    revision: int = IDENTITY_REVISION,
) -> uuid.UUID:
    """Generate a deterministic ``asset_id`` (UUIDv5).

    Canonical input is the pipe-separated concatenation (no whitespace) of:
    ``provider | provider_asset_id | product | acquired_at (ISO 8601 UTC,
    second precision) | spatial_extent (lon_min,lat_min,lon_max,lat_max, 6 dp) |
    revision``.

    Args:
        provider: Canonical provider name (e.g. ``sentinel2``).
        provider_asset_id: External identifier; ``None`` is treated as empty.
        product: Product type (e.g. ``MSIL2A``).
        acquired_at: UTC timestamp of sensor acquisition (second precision).
        spatial_extent: WGS84 bbox string ``lon_min,lat_min,lon_max,lat_max`` (6 dp).
        revision: Identity algorithm revision.

    Returns:
        Deterministic UUIDv5.

    Raises:
        ValueError: If ``acquired_at`` is naive or ``provider`` is empty.
    """
    if not provider:
        raise ValueError("provider must be non-empty")
    if acquired_at.tzinfo is None:
        raise ValueError("acquired_at must be timezone-aware (UTC)")

    pid = provider_asset_id if provider_asset_id else ""
    acquired_str = acquired_at.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S")
    canonical_input = f"{provider}|{pid}|{product}|{acquired_str}|{spatial_extent}|{revision}"

    return uuid.uuid5(NAMESPACE_UUID, canonical_input)


def generate_idempotency_key(
    provider: str,
    provider_asset_id: str | None,
    acquisition_revision: int,
    requested_product: str,
    canonical_area: str,
) -> str:
    """Generate a SHA-256 ``idempotency_key`` for the acquisition operation.

    Fields: ``provider | provider_asset_id | acquisition_revision |
    requested_product | canonical_area``. Two operations with the same
    key produce exactly one persisted asset (idempotent write).

    Returns:
        SHA-256 hex digest (64 chars).
    """
    pid = provider_asset_id if provider_asset_id else ""
    raw = f"{provider}|{pid}|{acquisition_revision}|{requested_product}|{canonical_area}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()
