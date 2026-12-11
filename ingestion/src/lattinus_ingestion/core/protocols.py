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
from typing import Any, Protocol

from lattinus_ingestion.core.models.asset import AcquisitionMetadata
from lattinus_ingestion.core.models.lineage import LineageEdge
from lattinus_ingestion.core.models.quality import ValidationReport
from lattinus_ingestion.core.models.storage import PersistRequest, PersistResult


class ConnectorProtocol(Protocol):
    """Structural contract for provider-specific connectors."""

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
    ) -> list[dict[str, Any]]:
        """Discover assets at the provider matching the given filters.

        Returns raw, provider-specific discovery results.
        """
        ...

    async def download(self, provider_asset_id: str, staging_path: str) -> str:
        """Download an asset to the staging area; return its SHA-256 checksum."""
        ...

    def map_metadata(self, raw_discovery: dict[str, Any]) -> AcquisitionMetadata:
        """Map provider-specific discovery metadata to ``AcquisitionMetadata``."""
        ...

    async def health_check(self) -> bool:
        """Return ``True`` if the provider is reachable and auth is valid."""
        ...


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


class ValidatorProtocol(Protocol):
    """Structural contract for the quality gate."""

    def validate(self, metadata: AcquisitionMetadata, checksum: str) -> ValidationReport:
        """Run the boundary quality gates and return an immutable report."""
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
