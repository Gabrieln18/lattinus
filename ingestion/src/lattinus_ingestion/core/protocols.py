"""Internal Protocols for structural subtyping (``typing.Protocol``).

Protocols live in ``core``; implementations live at the boundaries. Consumers
depend on the Protocol, never on a concrete implementation (Dependency
Inversion).
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Core
#
# File:         protocols.py
# Description:  Defines the internal structural Protocols (typing.Protocol).
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

from datetime import datetime
from typing import Any, Protocol, runtime_checkable

from lattinus_ingestion.core.models.artifact import StagedArtifact
from lattinus_ingestion.core.models.capabilities import ProviderCapabilities
from lattinus_ingestion.core.models.discovery import DiscoveredAsset, DiscoveryItem
from lattinus_ingestion.core.models.lineage import LineageEdge
from lattinus_ingestion.core.models.quality import ValidationReport
from lattinus_ingestion.core.models.storage import PersistRequest, PersistResult


@runtime_checkable
class ConnectorProtocol(Protocol):
    """Structural contract for provider-specific connectors.

    The five operations are the seam the runtime depends on; ``capabilities``
    lets it inspect a provider without importing the adapter or its external
    SDK.
    """

    capabilities: ProviderCapabilities
    """Static descriptor of what the connector supports."""

    async def authenticate(self) -> None:
        """Establish authentication with the external provider."""
        ...

    async def discover(
        self,
        *,
        bbox: tuple[float, float, float, float] | None = None,
        datetime_range: tuple[datetime, datetime] | None = None,
        product: str | None = None,
        **kwargs: Any,
    ) -> list[DiscoveryItem]:
        """Discover assets at the provider matching the given filters.

        Returns typed, still provider-shaped hits; canonicalization happens in
        ``map_metadata``.
        """
        ...

    async def download(self, provider_asset_id: str, staging_path: str) -> str:
        """Download an asset to the staging area; return its SHA-256 checksum."""
        ...

    def map_metadata(self, raw_discovery: DiscoveryItem) -> DiscoveredAsset:
        """Map a provider discovery hit to the canonical ``DiscoveredAsset``."""
        ...

    async def health_check(self) -> bool:
        """Return ``True`` if the provider is reachable and auth is valid."""
        ...


@runtime_checkable
class StoragePortProtocol(Protocol):
    """Structural contract for the Lattinus Storage SDK boundary.

    The Ingestion layer MUST NOT access S3/MinIO directly.
    """

    async def persist_bronze(self, request: PersistRequest) -> PersistResult:
        """Persist a validated asset in Bronze via the Storage SDK.

        Idempotent by ``request.idempotency_key``: two calls with the same key
        produce exactly one persisted asset.
        """
        ...


@runtime_checkable
class ValidatorProtocol(Protocol):
    """Structural contract for the quality gate."""

    def validate(self, artifact: StagedArtifact) -> ValidationReport:
        """Run the boundary quality gates and return an immutable report.

        The artifact carries the staged content path, its checksum and the
        acquisition metadata, so the gate can run both content-level and
        metadata-level checks.
        """
        ...


class LineageSinkProtocol(Protocol):
    """Structural contract for lineage/provenance recording (data-contracts §7)."""

    async def record_transition(self, edge: LineageEdge) -> None:
        """Record a single state-transition edge in the lineage graph."""
        ...


__all__ = [
    "ConnectorProtocol",
    "LineageSinkProtocol",
    "StoragePortProtocol",
    "ValidatorProtocol",
]
