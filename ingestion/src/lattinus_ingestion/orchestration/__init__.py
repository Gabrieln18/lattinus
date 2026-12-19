"""Orchestration: how a runtime cycle is scheduled and deployed.

This package is the boundary where an orchestration framework enters. The runtime
stays framework-agnostic; everything that touches Prefect lives under
``orchestration.prefect``.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Orchestration
#
# File:         __init__.py
# Description:  Marks the orchestration boundary of the Data Ingestion layer.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================
