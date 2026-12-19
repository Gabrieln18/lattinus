"""Unit tests for the Sentinel-2 connector (offline, via an injected gateway)."""

from __future__ import annotations

import asyncio
import hashlib
import pathlib
from datetime import UTC, datetime
from typing import Any

import pytest
from lattinus_ingestion.connectors.sentinel2 import Sentinel2Connector, Sentinel2Settings
from lattinus_ingestion.core.errors import AuthenticationError, TransferError
from lattinus_ingestion.core.models.enums import ContentFormat, Provider

ACQUIRED = datetime(2024, 6, 1, 10, 30, 0, tzinfo=UTC)
BBOX = (-44.0, -11.0, -43.0, -10.0)
PAYLOAD = b"sentinel-2-l2a-bytes"


class FakeProduct:
    def __init__(self, pid: str, props: dict[str, Any]) -> None:
        self.id = pid
        self.properties = props


class FakeGateway:
    """Minimal stand-in for the provider client the connector depends on."""

    def __init__(self, products: list[FakeProduct], providers: list[str] | None = None) -> None:
        self._products = products
        self._providers = providers if providers is not None else ["cop_dataspace"]
        self.preferred: str | None = None
        self.last_search: dict[str, Any] | None = None

    def available_providers(self) -> list[str]:
        return list(self._providers)

    def set_preferred_provider(self, name: str) -> None:
        self.preferred = name

    def search(self, **kwargs: Any) -> list[FakeProduct]:
        self.last_search = kwargs
        return list(self._products)

    def download(self, product: FakeProduct, output_dir: str | None = None, **kwargs: Any) -> str:
        target = pathlib.Path(output_dir or ".")
        target.mkdir(parents=True, exist_ok=True)
        written = target / "download.bin"
        written.write_bytes(PAYLOAD)
        return str(written)


def _product(pid: str = "S2B_MSIL2A_20240601T103009_N0500_R108_T23KMA") -> FakeProduct:
    return FakeProduct(
        pid,
        {
            "productType": "S2_MSI_L2A",
            "datetime": "2024-06-01T10:30:00Z",
            "cloudCover": 12.5,
            "bbox": list(BBOX),
            "collection": "SENTINEL-2",
        },
    )


def _connector(**kwargs: Any) -> Sentinel2Connector:
    return Sentinel2Connector(config=Sentinel2Settings(), **kwargs)


def test_capabilities_are_declared() -> None:
    caps = Sentinel2Connector.capabilities
    assert caps.provider is Provider.SENTINEL2_MSI
    assert caps.supports_cloud_cover is True
    assert ContentFormat.GEOTIFF in caps.formats


def test_discover_returns_typed_hits_and_forward_filters() -> None:
    gateway = FakeGateway([_product()])
    connector = _connector(gateway=gateway)
    items = asyncio.run(
        connector.discover(bbox=BBOX, datetime_range=(ACQUIRED, ACQUIRED)),
    )
    assert len(items) == 1
    item = items[0]
    assert item.provider_asset_id == "S2B_MSIL2A_20240601T103009_N0500_R108_T23KMA"
    assert item.product == "S2_MSI_L2A"
    assert item.acquired_at == ACQUIRED
    assert item.cloud_cover_pct == 12.5
    assert item.bbox == BBOX
    assert gateway.last_search is not None
    assert gateway.last_search["productType"] == "S2_MSI_L2A"
    assert gateway.last_search["geom"].startswith("POLYGON((")
    assert gateway.last_search["start"].startswith("2024-06-01T10:30:00")
    assert gateway.preferred == "cop_dataspace"


def test_map_metadata_is_deterministic_and_canonical() -> None:
    connector = _connector(gateway=FakeGateway([_product()]))
    item = asyncio.run(connector.discover(bbox=BBOX))[0]
    asset_a = connector.map_metadata(item)
    asset_b = connector.map_metadata(item)
    assert asset_a.asset_id == asset_b.asset_id
    assert asset_a.provider is Provider.SENTINEL2_MSI
    assert len(asset_a.idempotency_key) == 64
    assert asset_a.spatial_ref is not None
    assert asset_a.spatial_ref.bbox == BBOX
    assert asset_a.provider_asset_id == item.provider_asset_id


def test_download_returns_checksum_of_staged_file(tmp_path: pathlib.Path) -> None:
    connector = _connector(gateway=FakeGateway([_product()]))
    staging = tmp_path / "staging" / "asset.bin"
    asyncio.run(connector.discover(bbox=BBOX))
    checksum = asyncio.run(
        connector.download("S2B_MSIL2A_20240601T103009_N0500_R108_T23KMA", str(staging)),
    )
    assert staging.is_file()
    assert checksum == hashlib.sha256(PAYLOAD).hexdigest()


def test_download_unknown_asset_raises(tmp_path: pathlib.Path) -> None:
    connector = _connector(gateway=FakeGateway([]))
    with pytest.raises(TransferError):
        asyncio.run(connector.download("nope", str(tmp_path / "a.bin")))


def test_health_check_reflects_provider_availability() -> None:
    ok = _connector(gateway=FakeGateway([], providers=["cop_dataspace"]))
    bad = _connector(gateway=FakeGateway([], providers=["peps"]))
    assert asyncio.run(ok.health_check()) is True
    assert asyncio.run(bad.health_check()) is False


def test_authenticate_rejects_unknown_provider() -> None:
    connector = _connector(gateway=FakeGateway([], providers=["peps"]))
    with pytest.raises(AuthenticationError):
        asyncio.run(connector.authenticate())
