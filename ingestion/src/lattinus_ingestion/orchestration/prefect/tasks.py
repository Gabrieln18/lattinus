"""Prefect tasks wrapping the acquisition runtime.

Each task delegates straight to a runtime step. Prefect retries are left at the
framework default: retry/backoff over provider errors is a runtime policy, so the
tasks must not add a second, conflicting retry layer.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Orchestration
#
# File:         tasks.py
# Description:  Defines the Prefect tasks over the acquisition runtime.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

from prefect import task

from lattinus_ingestion.core.models.discovery import DiscoveryItem
from lattinus_ingestion.core.protocols import ConnectorProtocol
from lattinus_ingestion.runtime.acquisition import (
    AcquiredAsset,
    AcquisitionRequest,
    AcquisitionRuntime,
)


@task(name="discover")
async def discover_task(
    runtime: AcquisitionRuntime,
    connector: ConnectorProtocol,
    request: AcquisitionRequest | None = None,
) -> list[DiscoveryItem]:
    """Discover assets at the provider through the runtime."""
    return await runtime.discover(connector, request)


@task(name="stage")
async def stage_task(
    runtime: AcquisitionRuntime,
    connector: ConnectorProtocol,
    item: DiscoveryItem,
) -> AcquiredAsset:
    """Stage one discovered asset and compose its record through the runtime."""
    return await runtime.stage(connector, item)


__all__ = ["discover_task", "stage_task"]
