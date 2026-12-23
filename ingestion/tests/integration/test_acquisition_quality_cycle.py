"""Integration test: the full acquisition cycle with the quality gate.

Exercises the real chain — the Sentinel-2 connector over an injected gateway,
``AcquisitionRuntime``, the quality gate and the quarantine store — end to end
and offline. Only the external provider client is a stand-in; every internal
component is the production one.
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import pathlib
from datetime import UTC, datetime
from typing import Any

from lattinus_ingestion.catalog import (
    QualityGateValidator,
    QuarantineStore,
    Sentinel2BandInspector,
)
from lattinus_ingestion.connectors.sentinel2 import Sentinel2Connector, Sentinel2Settings
from lattinus_ingestion.core.models.enums import AssetState
from lattinus_ingestion.runtime import AcquisitionRequest, AcquisitionRuntime, StagingArea
from lattinus_ingestion.storage_adapter import LocalStorageAdapter

ACQUIRED = datetime(2024, 6, 1, 10, 30, 0, tzinfo=UTC)
BBOX = (-44.0, -11.0, -43.0, -10.0)
PRODUCT_ID = "S2B_MSIL2A_20240601T103009_N0500_R108_T23KMA"


class FakeProduct:
    def __init__(self, pid: str, props: dict[str, Any]) -> None:
        self.id = pid
        self.properties = props


class FakeGateway:
    """Stand-in for the provider client; writes a real (Geo)TIFF to disk."""

    def __init__(self, payload: bytes, providers: list[str] | None = None) -> None:
        self._payload = payload
        self._providers = providers if providers is not None else ["cop_dataspace"]
        self.preferred: str | None = None

    def available_providers(self) -> list[str]:
        return list(self._providers)

    def set_preferred_provider(self, name: str) -> None:
        self.preferred = name

    def search(self, **kwargs: Any) -> list[FakeProduct]:
        return [
            FakeProduct(
                PRODUCT_ID,
                {
                    "productType": "S2_MSI_L2A",
                    "datetime": "2024-06-01T10:30:00Z",
                    "cloudCover": 12.5,
                    "bbox": list(BBOX),
                    "collection": "SENTINEL-2",
                },
            )
        ]

    def download(self, product: FakeProduct, output_dir: str | None = None, **kwargs: Any) -> str:
        target = pathlib.Path(output_dir or ".")
        target.mkdir(parents=True, exist_ok=True)
        written = target / "download.bin"
        written.write_bytes(self._payload)
        return str(written)


def _validator() -> QualityGateValidator:
    return QualityGateValidator(content_inspector=Sentinel2BandInspector())


def test_valid_sentinel2_asset_is_acquired_and_validated(
    tmp_path: pathlib.Path, build_tiff
) -> None:
    staging = StagingArea.at(tmp_path / "staging")
    payload = build_tiff(13)
    connector = Sentinel2Connector(config=Sentinel2Settings(), gateway=FakeGateway(payload))
    runtime = AcquisitionRuntime(staging=staging, validator=_validator())

    acquired = asyncio.run(
        runtime.acquire(
            connector, AcquisitionRequest(bbox=BBOX, datetime_range=(ACQUIRED, ACQUIRED))
        )
    )

    assert len(acquired) == 1
    asset = acquired[0]
    assert asset.metadata.state is AssetState.VALIDATED
    assert asset.metadata.provider.value == "sentinel2_msi"
    assert asset.metadata.storage_checksum == hashlib.sha256(payload).hexdigest()
    assert asset.staging_path.is_file()


def test_wrong_band_count_is_quarantined_end_to_end(tmp_path: pathlib.Path, build_tiff) -> None:
    staging = StagingArea.at(tmp_path / "staging")
    quarantine = QuarantineStore.at(tmp_path / "quarantine")
    connector = Sentinel2Connector(config=Sentinel2Settings(), gateway=FakeGateway(build_tiff(4)))
    runtime = AcquisitionRuntime(staging=staging, validator=_validator(), quarantine=quarantine)

    acquired = asyncio.run(runtime.acquire(connector, AcquisitionRequest(bbox=BBOX)))
    asset = acquired[0]

    assert asset.metadata.state is AssetState.QUARANTINED
    report_file = quarantine.root / str(asset.metadata.asset_id) / "report.json"
    assert report_file.is_file()
    audit = json.loads(report_file.read_text(encoding="utf-8"))
    assert "band count" in audit["reason"]


def test_valid_sentinel2_asset_is_persisted_in_bronze(tmp_path: pathlib.Path, build_tiff) -> None:
    staging = StagingArea.at(tmp_path / "staging")
    storage = LocalStorageAdapter.at(tmp_path / "bronze")
    payload = build_tiff(13)
    connector = Sentinel2Connector(config=Sentinel2Settings(), gateway=FakeGateway(payload))
    runtime = AcquisitionRuntime(staging=staging, validator=_validator(), storage=storage)

    acquired = asyncio.run(
        runtime.acquire(
            connector, AcquisitionRequest(bbox=BBOX, datetime_range=(ACQUIRED, ACQUIRED))
        )
    )

    asset = acquired[0]
    assert asset.metadata.state is AssetState.PERSISTED
    directory = storage.root / "bronze" / asset.metadata.idempotency_key
    assert (directory / "result.json").is_file()
    event = json.loads((directory / "event.json").read_text(encoding="utf-8"))
    assert event["event_type"] == "asset.bronze.persisted"
    assert event["tier"] == "bronze"
    assert event["asset_id"] == str(asset.metadata.asset_id)


def test_rejected_asset_never_reaches_bronze(tmp_path: pathlib.Path, build_tiff) -> None:
    staging = StagingArea.at(tmp_path / "staging")
    storage = LocalStorageAdapter.at(tmp_path / "bronze")
    connector = Sentinel2Connector(config=Sentinel2Settings(), gateway=FakeGateway(build_tiff(4)))
    runtime = AcquisitionRuntime(staging=staging, validator=_validator(), storage=storage)

    acquired = asyncio.run(runtime.acquire(connector, AcquisitionRequest(bbox=BBOX)))
    asset = acquired[0]

    assert asset.metadata.state is AssetState.QUARANTINED
    assert not (storage.root / "bronze" / asset.metadata.idempotency_key).exists()
