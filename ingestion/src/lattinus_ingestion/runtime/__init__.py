"""Runtime: the provider-agnostic acquisition cycle.

This package is plain Python. It drives a connector through the shared seam,
paces and retries provider calls, stages the bytes and composes the acquisition
record. It imports no orchestration framework — scheduling, flow-level retries
and deployment belong to ``orchestration``.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Runtime
#
# File:         __init__.py
# Description:  Exposes the acquisition runtime and its supporting primitives.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from lattinus_ingestion.runtime.acquisition import (
    AcquiredAsset,
    AcquisitionRequest,
    AcquisitionRuntime,
)
from lattinus_ingestion.runtime.context import RunContext, new_correlation_id, new_run_id
from lattinus_ingestion.runtime.ratelimit import RateLimiter
from lattinus_ingestion.runtime.retry import RetryPolicy
from lattinus_ingestion.runtime.staging import StagingArea, sha256_file

__all__ = [
    "AcquiredAsset",
    "AcquisitionRequest",
    "AcquisitionRuntime",
    "RateLimiter",
    "RetryPolicy",
    "RunContext",
    "StagingArea",
    "new_correlation_id",
    "new_run_id",
    "sha256_file",
]
