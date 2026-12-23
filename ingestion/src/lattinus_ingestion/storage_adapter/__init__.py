"""Storage adapter: the concrete side of the Storage boundary.

The Ingestion layer never touches S3/MinIO; it speaks only the core
``StoragePortProtocol`` (``persist_bronze``). The implementation lives here, at
the boundary, and the runtime depends on the Protocol — never on this package.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Storage Adapter
#
# File:         __init__.py
# Description:  Exposes the storage adapter of the Ingestion boundary.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from lattinus_ingestion.storage_adapter.local import LocalStorageAdapter

__all__ = ["LocalStorageAdapter"]
