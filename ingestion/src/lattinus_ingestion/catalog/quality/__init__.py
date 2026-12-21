"""The quality gate of the acquisition catalog.

A staged asset must pass the boundary gates before it is fit to persist. This
subpackage holds the gate itself (``validator``), the pure checks it runs
(``checks``) and the auditable quarantine that keeps a rejected asset and its
report (``quarantine``).
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Catalog Quality
#
# File:         __init__.py
# Description:  Exposes the quality gate, its checks and the quarantine store.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from lattinus_ingestion.catalog.quality.checks import ContentInspector
from lattinus_ingestion.catalog.quality.inspectors import (
    SENTINEL2_L2A_BANDS,
    RasterBandInspector,
    Sentinel2BandInspector,
)
from lattinus_ingestion.catalog.quality.quarantine import QuarantineRecord, QuarantineStore
from lattinus_ingestion.catalog.quality.validator import QualityGateValidator

__all__ = [
    "SENTINEL2_L2A_BANDS",
    "ContentInspector",
    "QualityGateValidator",
    "QuarantineRecord",
    "QuarantineStore",
    "RasterBandInspector",
    "Sentinel2BandInspector",
]
