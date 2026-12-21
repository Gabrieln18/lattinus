"""Model vocabulary of the Data Ingestion layer.

This subpackage is the shared language of the layer: strict value objects and
records that every other module imports and no other module redefines. It is
pure data — no I/O, no provider knowledge, no orchestration.

Layout:
    base      LattinusModel (mutable) / ImmutableModel (frozen)
    enums     closed sets: Provider, AssetState, AssetTier, ContentFormat, ...
    spatial   SpatialRef
    capabilities ProviderCapabilities
    asset     AssetIdentity, AcquisitionMetadata
    artifact  StagedArtifact
    discovery DiscoveryItem, DiscoveredAsset
    quality   QualityCheckResult, ValidationReport
    storage   PersistRequest, PersistResult
    event     AssetBronzePersistedEvent
    lineage   LineageEdge
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Core Models
#
# File:         __init__.py
# Description:  Defines the shared data models and vocabulary of Data Ingestion.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from lattinus_ingestion.core.models.artifact import StagedArtifact
from lattinus_ingestion.core.models.asset import AcquisitionMetadata, AssetIdentity
from lattinus_ingestion.core.models.base import ImmutableModel, LattinusModel
from lattinus_ingestion.core.models.capabilities import ProviderCapabilities
from lattinus_ingestion.core.models.discovery import DiscoveredAsset, DiscoveryItem
from lattinus_ingestion.core.models.enums import (
    RETRYABLE_STORAGE_ERRORS,
    AssetState,
    AssetTier,
    CheckSeverity,
    CheckStatus,
    ContentFormat,
    Provider,
    QualityGate,
    StorageErrorCode,
)
from lattinus_ingestion.core.models.event import (
    EVENT_TYPE,
    SCHEMA_VERSION,
    AssetBronzePersistedEvent,
)
from lattinus_ingestion.core.models.lineage import LineageEdge
from lattinus_ingestion.core.models.quality import QualityCheckResult, ValidationReport
from lattinus_ingestion.core.models.spatial import SpatialRef
from lattinus_ingestion.core.models.storage import PersistRequest, PersistResult

__all__ = [
    "EVENT_TYPE",
    "RETRYABLE_STORAGE_ERRORS",
    "SCHEMA_VERSION",
    "AcquisitionMetadata",
    "AssetBronzePersistedEvent",
    "AssetIdentity",
    "AssetState",
    "AssetTier",
    "CheckSeverity",
    "CheckStatus",
    "ContentFormat",
    "DiscoveredAsset",
    "DiscoveryItem",
    "ImmutableModel",
    "LattinusModel",
    "LineageEdge",
    "PersistRequest",
    "PersistResult",
    "Provider",
    "ProviderCapabilities",
    "QualityCheckResult",
    "QualityGate",
    "SpatialRef",
    "StagedArtifact",
    "StorageErrorCode",
    "ValidationReport",
]
