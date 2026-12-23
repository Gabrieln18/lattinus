"""Shared fixtures: an offline connector and a fast, test-friendly runtime."""

from __future__ import annotations

import hashlib
import os
import pathlib
import struct
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

import pytest
from lattinus_ingestion.core.errors import DiscoveryError, TransferError
from lattinus_ingestion.core.identity import (
    IDENTITY_REVISION,
    generate_asset_id,
    generate_idempotency_key,
)
from lattinus_ingestion.core.models.artifact import StagedArtifact
from lattinus_ingestion.core.models.asset import AcquisitionMetadata
from lattinus_ingestion.core.models.capabilities import ProviderCapabilities
from lattinus_ingestion.core.models.discovery import DiscoveredAsset, DiscoveryItem
from lattinus_ingestion.core.models.enums import AssetState, ContentFormat, Provider
from lattinus_ingestion.core.models.spatial import SpatialRef
from lattinus_ingestion.runtime import AcquisitionRuntime, RetryPolicy, RunContext, StagingArea

# Keep Prefect's ephemeral-server logging out of the captured test output; the
# runtime's own structured logs are unaffected.
os.environ.setdefault("PREFECT_LOGGING_LEVEL", "CRITICAL")

ACQUIRED_AT = datetime(2024, 6, 1, 10, 30, 0, tzinfo=UTC)
BBOX = (-44.0, -11.0, -43.0, -10.0)
PAYLOAD = b"synthetic-provider-payload"


def _canonical_area(bbox: tuple[float, float, float, float]) -> str:
    lon_min, lat_min, lon_max, lat_max = bbox
    return f"{lon_min:.6f},{lat_min:.6f},{lon_max:.6f},{lat_max:.6f}"


class FakeConnector:
    """In-memory connector implementing the five-operation seam, offline."""

    provider = Provider.SENTINEL2_MSI
    capabilities = ProviderCapabilities(
        provider=Provider.SENTINEL2_MSI,
        products=["FAKE_L2A"],
        formats=[ContentFormat.GEOTIFF],
        supports_cloud_cover=True,
        requires_credentials=False,
    )

    def __init__(
        self,
        *,
        asset_ids: list[str] | None = None,
        payload: bytes = PAYLOAD,
        fail_discover: int = 0,
        fail_download: int = 0,
    ) -> None:
        self._asset_ids = list(asset_ids) if asset_ids is not None else ["fake-asset-1"]
        self._payload = payload
        self._fail_discover = fail_discover
        self._fail_download = fail_download
        self.authenticate_calls = 0
        self.discover_calls = 0
        self.download_calls = 0

    async def authenticate(self) -> None:
        self.authenticate_calls += 1

    async def discover(
        self,
        *,
        bbox: tuple[float, float, float, float] | None = None,
        datetime_range: tuple[datetime, datetime] | None = None,
        product: str | None = None,
        **kwargs: Any,
    ) -> list[DiscoveryItem]:
        self.discover_calls += 1
        if self._fail_discover > 0:
            self._fail_discover -= 1
            raise DiscoveryError("transient discovery failure")
        return [self._item(asset_id) for asset_id in self._asset_ids]

    async def download(self, provider_asset_id: str, staging_path: str) -> str:
        self.download_calls += 1
        if self._fail_download > 0:
            self._fail_download -= 1
            raise TransferError("transient transfer failure")
        target = pathlib.Path(staging_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(self._payload)
        return hashlib.sha256(self._payload).hexdigest()

    def map_metadata(self, raw_discovery: DiscoveryItem) -> DiscoveredAsset:
        provider_asset_id = raw_discovery.provider_asset_id
        area = _canonical_area(raw_discovery.bbox) if raw_discovery.bbox else ""
        provider_name = self.provider.value
        return DiscoveredAsset(
            asset_id=generate_asset_id(
                provider=provider_name,
                provider_asset_id=provider_asset_id,
                product=raw_discovery.product,
                acquired_at=raw_discovery.acquired_at,
                spatial_extent=area,
            ),
            idempotency_key=generate_idempotency_key(
                provider=provider_name,
                provider_asset_id=provider_asset_id,
                acquisition_revision=IDENTITY_REVISION,
                requested_product=raw_discovery.product,
                canonical_area=area,
            ),
            provider=self.provider,
            provider_asset_id=provider_asset_id,
            product=raw_discovery.product,
            acquired_at=raw_discovery.acquired_at,
            source_uri=raw_discovery.source_uri,
            format=raw_discovery.format,
            spatial_ref=SpatialRef(bbox=raw_discovery.bbox) if raw_discovery.bbox else None,
            cloud_cover_pct=raw_discovery.cloud_cover_pct,
            collection=raw_discovery.collection,
            provider_metadata_raw=raw_discovery.provider_metadata_raw,
        )

    async def health_check(self) -> bool:
        return True

    def _item(self, provider_asset_id: str) -> DiscoveryItem:
        return DiscoveryItem(
            provider_asset_id=provider_asset_id,
            product="FAKE_L2A",
            acquired_at=ACQUIRED_AT,
            source_uri=f"fake://{provider_asset_id}",
            bbox=BBOX,
            cloud_cover_pct=5.0,
            format=ContentFormat.GEOTIFF,
            collection="FAKE",
            provider_metadata_raw={"id": provider_asset_id},
        )


@pytest.fixture
def make_connector() -> Callable[..., FakeConnector]:
    def _make(**kwargs: Any) -> FakeConnector:
        return FakeConnector(**kwargs)

    return _make


@pytest.fixture
def staging(tmp_path: pathlib.Path) -> StagingArea:
    return StagingArea.at(tmp_path / "staging")


@pytest.fixture
def make_runtime(staging: StagingArea) -> Callable[..., AcquisitionRuntime]:
    """Build a runtime with zero-delay retries so tests do not sleep."""

    def _make(**kwargs: Any) -> AcquisitionRuntime:
        kwargs.setdefault("context", RunContext.create(staging.root))
        kwargs.setdefault(
            "retry",
            RetryPolicy(
                max_attempts=3,
                backoff_initial_seconds=0.0,
                backoff_max_seconds=0.0,
                jitter_seconds=0.0,
            ),
        )
        return AcquisitionRuntime(staging=staging, **kwargs)

    return _make


GEOTIFF_HEADER = b"II*\x00"


@pytest.fixture
def build_tiff() -> Callable[..., bytes]:
    """Build a minimal little-endian (Geo)TIFF carrying *band_count* samples."""

    def _build(band_count: int) -> bytes:
        header = b"II" + struct.pack("<H", 42) + struct.pack("<I", 8)
        entry = struct.pack("<HHII", 277, 3, 1, band_count)  # SamplesPerPixel, inline SHORT
        ifd = struct.pack("<H", 1) + entry + struct.pack("<I", 0)
        return header + ifd

    return _build


@pytest.fixture
def make_artifact(tmp_path: pathlib.Path) -> Callable[..., StagedArtifact]:
    """Build a staged artifact with a detectable header and consistent fields.

    Override any ``AcquisitionMetadata`` field (or ``payload``/``checksum``) to
    break exactly one gate while the rest stay valid.
    """

    def _make(
        *,
        payload: bytes = GEOTIFF_HEADER + b"\x00" * 32,
        filename: str = "payload",
        checksum: str | None = None,
        **overrides: Any,
    ) -> StagedArtifact:
        content_path = tmp_path / filename
        content_path.write_bytes(payload)
        digest = checksum if checksum is not None else hashlib.sha256(payload).hexdigest()
        fields: dict[str, Any] = {
            "asset_id": generate_asset_id(
                provider=Provider.SENTINEL2_MSI.value,
                provider_asset_id="fake-asset-1",
                product="FAKE_L2A",
                acquired_at=ACQUIRED_AT,
                spatial_extent=_canonical_area(BBOX),
            ),
            "idempotency_key": generate_idempotency_key(
                provider=Provider.SENTINEL2_MSI.value,
                provider_asset_id="fake-asset-1",
                acquisition_revision=IDENTITY_REVISION,
                requested_product="FAKE_L2A",
                canonical_area=_canonical_area(BBOX),
            ),
            "provider": Provider.SENTINEL2_MSI,
            "provider_asset_id": "fake-asset-1",
            "product": "FAKE_L2A",
            "acquired_at": ACQUIRED_AT,
            "ingested_at": ACQUIRED_AT,
            "storage_checksum": digest,
            "source_uri": "fake://fake-asset-1",
            "run_id": "run-1",
            "correlation_id": "corr-1",
            "state": AssetState.STAGED,
            "format": ContentFormat.GEOTIFF,
            "size_bytes": len(payload),
            "spatial_ref": SpatialRef(bbox=BBOX),
            "cloud_cover_pct": 5.0,
        }
        fields.update(overrides)
        return StagedArtifact(
            metadata=AcquisitionMetadata(**fields),
            staging_path=str(content_path),
            checksum=digest,
        )

    return _make


class FakeEodagProduct:
    """Minimal stand-in for an EODAG product (id + properties)."""

    def __init__(self, pid: str, props: dict[str, Any]) -> None:
        self.id = pid
        self.properties = props


class FakeEodagGateway:
    """Offline stand-in for the EODAG provider client used by eodag connectors."""

    def __init__(
        self,
        products: list[FakeEodagProduct] | None = None,
        *,
        providers: list[str] | None = None,
        payload: bytes = PAYLOAD,
    ) -> None:
        self._products = products if products is not None else []
        self._providers = providers if providers is not None else ["cop_dataspace"]
        self._payload = payload
        self.preferred: str | None = None
        self.last_search: dict[str, Any] | None = None

    def available_providers(self) -> list[str]:
        return list(self._providers)

    def set_preferred_provider(self, name: str) -> None:
        self.preferred = name

    def search(self, **kwargs: Any) -> list[FakeEodagProduct]:
        self.last_search = kwargs
        return list(self._products)

    def download(
        self, product: FakeEodagProduct, output_dir: str | None = None, **kwargs: Any
    ) -> str:
        target = pathlib.Path(output_dir or ".")
        target.mkdir(parents=True, exist_ok=True)
        written = target / "download.bin"
        written.write_bytes(self._payload)
        return str(written)


@pytest.fixture
def make_eodag_gateway() -> Callable[..., FakeEodagGateway]:
    def _make(**kwargs: Any) -> FakeEodagGateway:
        return FakeEodagGateway(**kwargs)

    return _make


@pytest.fixture
def make_eodag_product() -> Callable[..., FakeEodagProduct]:
    def _make(pid: str = "FAKE-SCENE-1", **props: Any) -> FakeEodagProduct:
        base: dict[str, Any] = {
            "productType": "FAKE_L2A",
            "datetime": "2024-06-01T10:30:00Z",
            "cloudCover": 12.5,
            "bbox": list(BBOX),
            "collection": "FAKE",
        }
        base.update(props)
        return FakeEodagProduct(pid, base)

    return _make
