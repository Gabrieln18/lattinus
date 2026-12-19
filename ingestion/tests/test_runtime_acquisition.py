"""Tests for the acquisition cycle over an offline connector."""

from __future__ import annotations

import asyncio
import hashlib

from lattinus_ingestion.core.models.enums import AssetState
from lattinus_ingestion.runtime import AcquisitionRequest, AcquisitionRuntime

PAYLOAD = b"synthetic-provider-payload"


def test_acquire_composes_the_full_record(make_connector, make_runtime) -> None:
    connector = make_connector()
    runtime = make_runtime()

    results = asyncio.run(
        runtime.acquire(connector, AcquisitionRequest(bbox=(-44.0, -11.0, -43.0, -10.0)))
    )

    assert len(results) == 1
    asset = results[0]
    assert asset.metadata.state is AssetState.STAGED
    assert asset.metadata.storage_checksum == hashlib.sha256(PAYLOAD).hexdigest()
    assert asset.metadata.size_bytes == len(PAYLOAD)
    assert asset.metadata.run_id == runtime.context.run_id
    assert asset.metadata.correlation_id == runtime.context.correlation_id
    assert asset.metadata.provider_asset_id == "fake-asset-1"
    assert asset.staging_path.is_file()


def test_second_run_is_deduplicated_by_staging(make_connector, make_runtime) -> None:
    connector = make_connector()
    runtime = make_runtime()

    first = asyncio.run(runtime.acquire(connector))
    assert connector.download_calls == 1

    second = asyncio.run(runtime.acquire(connector))
    assert connector.download_calls == 1
    assert second[0].deduplicated is True
    assert second[0].metadata.asset_id == first[0].metadata.asset_id


def test_transfer_failure_is_retried(make_connector, make_runtime) -> None:
    connector = make_connector(fail_download=1)
    runtime = make_runtime()

    results = asyncio.run(runtime.acquire(connector))

    assert connector.download_calls == 2
    assert results[0].deduplicated is False


def test_discovery_failure_is_retried(make_connector, make_runtime) -> None:
    connector = make_connector(fail_discover=1)
    runtime = make_runtime()

    results = asyncio.run(runtime.acquire(connector))

    assert connector.discover_calls == 2
    assert len(results) == 1


def test_every_discovered_asset_is_staged(make_connector, make_runtime) -> None:
    connector = make_connector(asset_ids=["a", "b", "c"])
    runtime = make_runtime()

    results = asyncio.run(runtime.acquire(connector))

    assert len(results) == 3
    assert connector.download_calls == 3
    assert {item.metadata.provider_asset_id for item in results} == {"a", "b", "c"}


def test_runtime_uses_injected_staging_root(make_connector, make_runtime) -> None:
    connector = make_connector()
    runtime = make_runtime()
    asyncio.run(runtime.acquire(connector))
    assert runtime.staging.root.exists()
    assert isinstance(runtime, AcquisitionRuntime)
