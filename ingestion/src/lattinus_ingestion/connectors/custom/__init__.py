"""Pluggable provider connectors.

Exposes the :class:`CustomProvider` base a third-party plugin subclasses, plus
its EODAG mapping settings. The class it produces is discovered through the
connector registry, not imported by the core.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Connectors
#
# File:         __init__.py
# Description:  Declares the pluggable custom-provider connector package.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from lattinus_ingestion.connectors.custom.config import CustomProviderSettings
from lattinus_ingestion.connectors.custom.provider import CustomProvider

__all__ = ["CustomProvider", "CustomProviderSettings"]
