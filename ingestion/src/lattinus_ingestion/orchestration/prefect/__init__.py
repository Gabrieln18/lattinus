"""Prefect orchestration: tasks and the acquisition flow.

A task is the unit Prefect observes and traces; the work itself stays in the
runtime. The wrappers here only expose the runtime's steps to the scheduler, so
the cycle is defined once — in ``runtime`` — and merely composed here.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Orchestration
#
# File:         __init__.py
# Description:  Exposes the Prefect acquisition flow and its tasks.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from lattinus_ingestion.orchestration.prefect.flows import acquisition_flow
from lattinus_ingestion.orchestration.prefect.tasks import discover_task, stage_task

__all__ = ["acquisition_flow", "discover_task", "stage_task"]
