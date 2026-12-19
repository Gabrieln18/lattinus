"""Configuration of the Sentinel-2 connector, loaded from the environment.

Credentials are intentionally absent: the underlying provider client reads them
from its own environment/secret configuration, so no token, URL or credential is
ever stored in code, config files or logs. What the connector configures here is
only which provider to use and how to narrow a search.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Connectors
#
# File:         config.py
# Description:  Loads the Sentinel-2 connector configuration.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict

from lattinus_ingestion.core.models.enums import ContentFormat


class Sentinel2Settings(BaseSettings):
    """Sentinel-2 connector configuration, injected into the adapter."""

    model_config = SettingsConfigDict(
        env_prefix="LATTINUS_SENTINEL2_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="forbid",
    )

    search_provider: str = "cop_dataspace"
    product_type: str = "S2_MSI_L2A"
    search_limit: int = 20
    cloud_cover_max: float = 100.0
    delivered_format: ContentFormat = ContentFormat.GEOTIFF


__all__ = ["Sentinel2Settings"]
