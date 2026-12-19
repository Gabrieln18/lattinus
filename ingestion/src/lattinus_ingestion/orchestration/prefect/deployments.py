"""Deployment definition for the acquisition flow — not yet implemented.

Interactive runs go through ``acquisition_flow`` directly. Registering a
deployment (schedule, work pool, infrastructure) is operational work that depends
on the target environment, so this module is a documented stub until that
environment is defined.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Orchestration
#
# File:         deployments.py
# Description:  Placeholder for the acquisition-flow deployment definition.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

from lattinus_ingestion.orchestration.prefect.flows import acquisition_flow


def build_deployment() -> None:
    """Register the acquisition deployment against a Prefect server.

    Intentionally unimplemented: the schedule, work pool and infrastructure are
    environment-specific and are configured when that environment exists.
    """
    raise NotImplementedError("acquisition deployment is not configured yet")


__all__ = ["acquisition_flow", "build_deployment"]
