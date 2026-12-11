"""Spatial reference metadata reserved on each asset.

The Ingestion contract only requires that the metadata model reserves a
``spatial_ref`` slot and that the connector populates what the provider supplies.
The concrete geospatial semantics (canonical CRS, geometry validity, nodata,
resampling) belong to the geospatial-engineer.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Core Models
#
# File:         spatial.py
# Description:  Defines the spatial reference metadata model.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

from typing import Any

from lattinus_ingestion.core.models.base import ImmutableModel


class SpatialRef(ImmutableModel):
    """Spatial reference captured at acquisition, in the provider's native CRS.

    ``epsg``/``bbox``/``geometry`` describe the asset as delivered. ``epsg`` is
    required for spatial data; ``EPSG:4326`` is an interchange CRS only, never a
    storage/analysis CRS.
    """

    epsg: int | None = None
    bbox: tuple[float, float, float, float] | None = None
    geometry_type: str | None = None
    geometry: dict[str, Any] | None = None
