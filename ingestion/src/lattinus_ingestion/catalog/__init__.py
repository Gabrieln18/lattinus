"""Operational catalog of the acquisition: validation, identity and lineage.

This is the internal registry of the acquisition cycle — not the platform's
global Metadata Catalog. It holds the quality gate that decides whether a staged
asset is fit to persist, plus the minimum lineage plumbing around a run.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Catalog
#
# File:         __init__.py
# Description:  Declares the operational catalog package of the acquisition.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from lattinus_ingestion.catalog.quality import (
    ContentInspector,
    QualityGateValidator,
    QuarantineRecord,
    QuarantineStore,
    RasterBandInspector,
    Sentinel2BandInspector,
)

__all__ = [
    "ContentInspector",
    "QualityGateValidator",
    "QuarantineRecord",
    "QuarantineStore",
    "RasterBandInspector",
    "Sentinel2BandInspector",
]
