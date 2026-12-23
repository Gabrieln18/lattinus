"""Unit tests for the reference storage adapter (``persist_bronze``)."""

from __future__ import annotations

import asyncio
import json
import pathlib

from lattinus_ingestion.core.models.artifact import StagedArtifact
from lattinus_ingestion.core.models.enums import StorageErrorCode
from lattinus_ingestion.core.models.storage import PersistRequest
from lattinus_ingestion.storage_adapter import LocalStorageAdapter


def _request(artifact: StagedArtifact, *, content_ref: str | None = None) -> PersistRequest:
    metadata = artifact.metadata
    return PersistRequest(
        asset_id=metadata.asset_id,
        provider_asset_id=metadata.provider_asset_id,
        idempotency_key=metadata.idempotency_key,
        provider=metadata.provider,
        acquired_at=metadata.acquired_at,
        content_ref=content_ref if content_ref is not None else artifact.staging_path,
        content_type="image/tiff",
        format=metadata.format,
        size_bytes=metadata.size_bytes or 0,
        checksum=artifact.checksum,
        metadata=metadata,
        correlation_id=metadata.correlation_id,
    )


def test_persist_bronze_writes_payload_result_and_event(
    make_artifact, tmp_path: pathlib.Path
) -> None:
    adapter = LocalStorageAdapter.at(tmp_path / "bronze")
    artifact = make_artifact(payload=b"II*\x00" + b"\x01" * 16)

    result = asyncio.run(adapter.persist_bronze(_request(artifact)))

    assert result.success is True
    assert result.deduplicated is False
    assert result.tier is not None and result.tier.value == "bronze"
    assert result.storage_uri is not None and result.storage_uri.startswith("lattinus://bronze/")

    directory = adapter.root / "bronze" / artifact.metadata.idempotency_key
    assert (directory / "result.json").is_file()
    assert (directory / "event.json").is_file()
    assert (directory / pathlib.Path(artifact.staging_path).name).is_file()


def test_persist_bronze_is_idempotent_by_key(make_artifact, tmp_path: pathlib.Path) -> None:
    adapter = LocalStorageAdapter.at(tmp_path / "bronze")
    artifact = make_artifact()

    first = asyncio.run(adapter.persist_bronze(_request(artifact)))
    second = asyncio.run(adapter.persist_bronze(_request(artifact)))

    assert first.deduplicated is False
    assert second.deduplicated is True
    assert second.storage_asset_id == first.storage_asset_id
    assert second.storage_uri == first.storage_uri
    assert second.event_id == first.event_id


def test_missing_content_fails_non_retryable(make_artifact, tmp_path: pathlib.Path) -> None:
    adapter = LocalStorageAdapter.at(tmp_path / "bronze")
    artifact = make_artifact()

    result = asyncio.run(
        adapter.persist_bronze(_request(artifact, content_ref=str(tmp_path / "absent.bin")))
    )

    assert result.success is False
    assert result.error_code is StorageErrorCode.INVALID_REQUEST
    assert result.retryable is False


def test_event_payload_matches_the_bronze_event(make_artifact, tmp_path: pathlib.Path) -> None:
    adapter = LocalStorageAdapter.at(tmp_path / "bronze")
    artifact = make_artifact()

    result = asyncio.run(adapter.persist_bronze(_request(artifact)))

    event_file = adapter.root / "bronze" / artifact.metadata.idempotency_key / "event.json"
    event = json.loads(event_file.read_text(encoding="utf-8"))
    assert event["event_type"] == "asset.bronze.persisted"
    assert event["tier"] == "bronze"
    assert event["event_id"] == result.event_id
    assert event["asset_id"] == str(artifact.metadata.asset_id)
