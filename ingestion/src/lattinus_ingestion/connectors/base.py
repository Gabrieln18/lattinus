"""Shared base for provider connectors.

A concrete connector implements only what is specific to its provider; the
invariant choreography shared by every provider lives here:

- the public five-operation contract (``authenticate``, ``discover``,
  ``download``, ``map_metadata``, ``health_check``);
- single, idempotent authentication (``ensure_authenticated``);
- staging plumbing on ``download``: create the destination directory, delegate
  the raw fetch to ``_fetch``, enforce the configured size limit, and compute
  the content checksum.

External SDKs are a provider concern and are imported inside the adapter, never
here — the base stays on the core vocabulary plus the standard library.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Connectors
#
# File:         base.py
# Description:  Defines the BaseConnector abstract base and shared plumbing.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

import hashlib
import pathlib
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, ClassVar

from lattinus_ingestion.core.config import Settings
from lattinus_ingestion.core.errors import ValidationError
from lattinus_ingestion.core.models.capabilities import ProviderCapabilities
from lattinus_ingestion.core.models.discovery import DiscoveredAsset, DiscoveryItem
from lattinus_ingestion.core.models.enums import Provider

_CHUNK_SIZE = 1024 * 1024


class BaseConnector(ABC):
    """Abstract base for a provider connector.

    Subclasses set :attr:`provider` and :attr:`capabilities` and implement the
    provider-specific hooks: ``authenticate``, ``discover``, ``_fetch``,
    ``map_metadata`` and ``health_check``.
    """

    provider: ClassVar[Provider]
    capabilities: ClassVar[ProviderCapabilities]

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings if settings is not None else Settings()
        self._authenticated = False

    @property
    def settings(self) -> Settings:
        """Connector configuration (injected, never hard-coded)."""
        return self._settings

    async def ensure_authenticated(self) -> None:
        """Authenticate once per connector instance (idempotent)."""
        if not self._authenticated:
            await self.authenticate()
            self._authenticated = True

    @abstractmethod
    async def authenticate(self) -> None:
        """Establish authentication with the external provider."""

    @abstractmethod
    async def discover(
        self,
        *,
        bbox: tuple[float, float, float, float] | None = None,
        datetime_range: tuple[datetime, datetime] | None = None,
        product: str | None = None,
        **kwargs: Any,
    ) -> list[DiscoveryItem]:
        """Discover assets at the provider matching the given filters."""

    @abstractmethod
    async def _fetch(self, provider_asset_id: str, destination: str) -> None:
        """Fetch the raw provider content into ``destination``.

        Provider-specific: handle auth, protocol, format and rate limits. The
        base :meth:`download` wraps this with the shared staging plumbing.
        """

    @abstractmethod
    def map_metadata(self, raw_discovery: DiscoveryItem) -> DiscoveredAsset:
        """Map a provider discovery hit to the canonical ``DiscoveredAsset``."""

    @abstractmethod
    async def health_check(self) -> bool:
        """Return ``True`` if the provider is reachable and auth is valid."""

    async def download(self, provider_asset_id: str, staging_path: str) -> str:
        """Download an asset to ``staging_path`` and return its SHA-256 checksum.

        Delegates the raw transfer to :meth:`_fetch`, then enforces the size
        limit and computes the checksum over the staged content.
        """
        destination = pathlib.Path(staging_path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        await self._fetch(provider_asset_id, staging_path)
        if not destination.is_file():
            raise ValidationError(
                f"fetch did not produce a staged file at {staging_path}",
            )
        self._enforce_size_limit(destination)
        return self._checksum(destination)

    def _enforce_size_limit(self, path: pathlib.Path) -> None:
        size = path.stat().st_size
        if size > self._settings.max_asset_size_bytes:
            raise ValidationError(
                f"staged asset exceeds max_asset_size_bytes "
                f"({size} > {self._settings.max_asset_size_bytes})",
            )

    @staticmethod
    def _checksum(path: pathlib.Path) -> str:
        digest = hashlib.sha256()
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(_CHUNK_SIZE), b""):
                digest.update(chunk)
        return digest.hexdigest()


__all__ = ["BaseConnector"]
