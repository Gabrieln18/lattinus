"""Sentinel-2 provider connector package."""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Connectors
#
# File:         __init__.py
# Description:  Declares the Sentinel-2 connector package.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from lattinus_ingestion.connectors.sentinel2.config import Sentinel2Settings
from lattinus_ingestion.connectors.sentinel2.connector import Sentinel2Connector

__all__ = ["Sentinel2Connector", "Sentinel2Settings"]
