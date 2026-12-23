"""Contract test: the storage adapter honors the storage seam.

The runtime depends on the structural ``StoragePortProtocol`` (``persist_bronze``),
not on a concrete adapter. This test pins that the adapter satisfies the contract
and that the single-request signature does not drift.
"""

from __future__ import annotations

import inspect

from lattinus_ingestion.core.protocols import StoragePortProtocol
from lattinus_ingestion.storage_adapter import LocalStorageAdapter


def test_adapter_satisfies_storage_protocol() -> None:
    assert isinstance(LocalStorageAdapter.at("/tmp/lattinus-bronze-contract"), StoragePortProtocol)


def test_persist_bronze_takes_a_single_request_and_is_async() -> None:
    assert inspect.iscoroutinefunction(LocalStorageAdapter.persist_bronze)
    params = list(inspect.signature(LocalStorageAdapter.persist_bronze).parameters)
    assert params == ["self", "request"]
