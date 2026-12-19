"""Static capability descriptor declared by every provider connector.

A connector advertises what it can do through a ``ProviderCapabilities`` value,
so runtime and catalog layers can reason about a provider without importing its
adapter or its external SDK. The descriptor is data only: it names the products,
formats and search axes the connector supports.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Core Models
#
# File:         capabilities.py
# Description:  Declares the ProviderCapabilities descriptor of connectors.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

from pydantic import Field

from lattinus_ingestion.core.models.base import ImmutableModel
from lattinus_ingestion.core.models.enums import ContentFormat, Provider


class ProviderCapabilities(ImmutableModel):
    """What a connector declares it can do, in Lattinus vocabulary."""

    provider: Provider = Field(..., description="Canonical provider this descriptor belongs to")
    products: list[str] = Field(
        default_factory=list, description="Product types supported (provider vocabulary)"
    )
    formats: list[ContentFormat] = Field(
        default_factory=list, description="Canonical formats the connector can deliver"
    )
    supports_bbox: bool = Field(default=True, description="Discovery accepts a spatial extent")
    supports_datetime_range: bool = Field(
        default=True, description="Discovery accepts an acquisition time range"
    )
    supports_cloud_cover: bool = Field(
        default=False, description="Discovery can filter/report cloud cover"
    )
    requires_credentials: bool = Field(
        default=True, description="Access needs authentication at the provider"
    )


__all__ = ["ProviderCapabilities"]
