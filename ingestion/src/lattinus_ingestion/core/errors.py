"""Exception hierarchy for the Data Ingestion layer.

Errors are handled explicitly, never swallowed.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Core
#
# File:         errors.py
# Description:  Defines the exception hierarchy of the Data Ingestion layer.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

from lattinus_ingestion.core.models.enums import AssetState


class IngestionError(Exception):
    """Base exception for all Ingestion-layer errors."""

    def __init__(self, message: str, *, asset_id: str | None = None) -> None:
        super().__init__(message)
        self.asset_id = asset_id


class ConfigurationError(IngestionError):
    """Configuration is missing, invalid, or inconsistent."""


class ConnectorError(IngestionError):
    """Base for connector/provider-related errors."""


class AuthenticationError(ConnectorError):
    """Authentication or authorization failure at the provider."""


class DiscoveryError(ConnectorError):
    """Asset discovery failed at the provider."""


class TransferError(ConnectorError):
    """Data transfer (download/stream) failed."""


class ConnectorNotFoundError(ConnectorError):
    """A connector was requested by a name that is not registered."""


class ValidationError(IngestionError):
    """Data integrity or quality validation failed."""


class StorageError(IngestionError):
    """Storage SDK or persistence operation failed."""


class OrchestrationError(IngestionError):
    """Orchestration/flow execution error."""


class InvalidStateTransitionError(IngestionError):
    """Attempted an invalid state machine transition."""

    def __init__(
        self,
        *,
        current: AssetState,
        target: AssetState,
        message: str | None = None,
    ) -> None:
        msg = message or f"Invalid state transition: {current.value} -> {target.value}"
        super().__init__(msg)
        self.current = current
        self.target = target
