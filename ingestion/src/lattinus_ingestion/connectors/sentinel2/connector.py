"""Sentinel-2 provider connector.

Wraps an EODAG-backed search/download gateway behind the shared
:class:`~lattinus_ingestion.connectors.eodag.EodagConnector` mechanics. Everything
specific to Sentinel-2 (provider identity, capabilities and the EODAG mapping in
:class:`Sentinel2Settings`) stays in this adapter; the core vocabulary it
produces is the same for every provider.

The external gateway is injectable so the connector can be exercised offline.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Connectors
#
# File:         connector.py
# Description:  Implements the Sentinel-2 provider connector.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

from typing import Any

from lattinus_ingestion.connectors.eodag import EodagConnector, EodagGateway
from lattinus_ingestion.connectors.sentinel2.config import Sentinel2Settings
from lattinus_ingestion.core.models.capabilities import ProviderCapabilities
from lattinus_ingestion.core.models.enums import ContentFormat, Provider


class Sentinel2Connector(EodagConnector):
    """Connector for the Sentinel-2 MSI L2A product family."""

    provider = Provider.SENTINEL2_MSI
    capabilities = ProviderCapabilities(
        provider=Provider.SENTINEL2_MSI,
        products=["S2_MSI_L2A"],
        formats=[ContentFormat.GEOTIFF, ContentFormat.COG],
        supports_bbox=True,
        supports_datetime_range=True,
        supports_cloud_cover=True,
        requires_credentials=True,
    )

    def __init__(
        self,
        settings: Any = None,
        *,
        config: Sentinel2Settings | None = None,
        gateway: EodagGateway | None = None,
    ) -> None:
        super().__init__(
            settings,
            config=config if config is not None else Sentinel2Settings(),
            gateway=gateway,
        )

    @property
    def config(self) -> Sentinel2Settings:
        """Sentinel-2-specific configuration."""
        return self._config  # type: ignore[return-value]


__all__ = ["EodagGateway", "Sentinel2Connector"]
