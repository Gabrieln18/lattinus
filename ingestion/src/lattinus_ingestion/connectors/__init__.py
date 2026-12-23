"""Provider connectors: adapters that encapsulate external data providers.

Each provider specifics live in its own subpackage (e.g. ``sentinel2``) and are
reached through the shared :class:`~lattinus_ingestion.connectors.base.BaseConnector`
contract. External provider SDKs are imported here and nowhere else in the layer.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Connectors
#
# File:         __init__.py
# Description:  Declares the provider-connectors package.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from lattinus_ingestion.connectors.base import BaseConnector
from lattinus_ingestion.connectors.registry import (
    ENTRY_POINT_GROUP,
    ConnectorRegistry,
    available_connectors,
    get_connector,
    register_connector,
)

__all__ = [
    "ENTRY_POINT_GROUP",
    "BaseConnector",
    "ConnectorRegistry",
    "available_connectors",
    "get_connector",
    "register_connector",
]
