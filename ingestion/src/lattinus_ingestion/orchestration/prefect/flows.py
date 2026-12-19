"""The acquisition flow: the whole cycle as one Prefect flow.

The flow composes the runtime steps — it does not reimplement them. Discovery
runs once, then each hit is staged in turn; the sense of a "complete acquisition"
lives in the runtime, and the flow only schedules it.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Orchestration
#
# File:         flows.py
# Description:  Defines the Prefect acquisition flow.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

from prefect import flow

from lattinus_ingestion.core.protocols import ConnectorProtocol
from lattinus_ingestion.orchestration.prefect.tasks import discover_task, stage_task
from lattinus_ingestion.runtime.acquisition import (
    AcquiredAsset,
    AcquisitionRequest,
    AcquisitionRuntime,
)


@flow(name="lattinus-acquisition", log_prints=True)
async def acquisition_flow(
    runtime: AcquisitionRuntime,
    connector: ConnectorProtocol,
    request: AcquisitionRequest | None = None,
) -> list[AcquiredAsset]:
    """Discover at the provider, then stage every hit as a separate task."""
    items = await discover_task(runtime, connector, request)
    return [await stage_task(runtime, connector, item) for item in items]


__all__ = ["acquisition_flow"]
