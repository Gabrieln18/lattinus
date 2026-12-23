"""Tests for the persistence step inside the acquisition cycle."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime

import pytest
from lattinus_ingestion.catalog import QualityGateValidator
from lattinus_ingestion.core.errors import StorageError
from lattinus_ingestion.core.models.enums import AssetState, StorageErrorCode
from lattinus_ingestion.core.models.storage import PersistRequest, PersistResult


class FakeStorage:
    """Offline storage seam: records requests and returns a configured outcome."""

    def __init__(self, *, error_code: StorageErrorCode | None = None) -> None:
        self._error_code = error_code
        self.requests: list[PersistRequest] = []

    async def persist_bronze(self, request: PersistRequest) -> PersistResult:
        self.requests.append(request)
        if self._error_code is not None:
            return PersistResult.fail(error_code=self._error_code, error="forced failure")
        return PersistResult.ok(
            storage_asset_id=f"bronze-{request.idempotency_key}",
            storage_uri=f"lattinus://bronze/{request.idempotency_key}/payload",
            written_at=datetime.now(UTC),
            event_id="evt-1",
        )


def test_acquire_persists_a_validated_asset(make_connector, make_runtime) -> None:
    storage = FakeStorage()
    runtime = make_runtime(validator=QualityGateValidator(), storage=storage)

    results = asyncio.run(runtime.acquire(make_connector()))

    asset = results[0]
    assert asset.metadata.state is AssetState.PERSISTED
    assert len(storage.requests) == 1
    request = storage.requests[0]
    assert request.idempotency_key == asset.metadata.idempotency_key
    assert request.checksum == asset.checksum
    assert request.quality_report is not None
    assert request.quality_report.passed is True


def test_retryable_storage_failure_moves_the_asset_to_retrying(
    make_connector, make_runtime
) -> None:
    storage = FakeStorage(error_code=StorageErrorCode.TIMEOUT)
    runtime = make_runtime(validator=QualityGateValidator(), storage=storage)

    results = asyncio.run(runtime.acquire(make_connector()))

    assert results[0].metadata.state is AssetState.RETRYING


def test_definitive_storage_failure_moves_the_asset_to_failed(make_connector, make_runtime) -> None:
    storage = FakeStorage(error_code=StorageErrorCode.INVALID_REQUEST)
    runtime = make_runtime(validator=QualityGateValidator(), storage=storage)

    results = asyncio.run(runtime.acquire(make_connector()))

    assert results[0].metadata.state is AssetState.FAILED


def test_acquire_without_storage_leaves_the_asset_validated(make_connector, make_runtime) -> None:
    runtime = make_runtime(validator=QualityGateValidator())

    results = asyncio.run(runtime.acquire(make_connector()))

    assert results[0].metadata.state is AssetState.VALIDATED


def test_persist_without_a_storage_boundary_raises(make_connector, make_runtime) -> None:
    runtime = make_runtime(validator=QualityGateValidator())
    items = asyncio.run(runtime.discover(make_connector()))
    asset = asyncio.run(runtime.stage(make_connector(), items[0]))

    with pytest.raises(StorageError):
        asyncio.run(runtime.persist(asset))


def test_only_a_validated_asset_may_be_persisted(make_connector, make_runtime) -> None:
    storage = FakeStorage()
    runtime = make_runtime(storage=storage)
    connector = make_connector()
    items = asyncio.run(runtime.discover(connector))
    asset = asyncio.run(runtime.stage(connector, items[0]))
    assert asset.metadata.state is AssetState.STAGED

    with pytest.raises(StorageError):
        asyncio.run(runtime.persist(asset))
    assert storage.requests == []
