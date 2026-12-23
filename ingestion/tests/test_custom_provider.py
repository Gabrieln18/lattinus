"""Unit tests for the pluggable CustomProvider (offline, via an injected gateway)."""

from __future__ import annotations

import asyncio
import hashlib
import pathlib
from datetime import UTC, datetime

from lattinus_ingestion.connectors.custom import CustomProvider, CustomProviderSettings
from lattinus_ingestion.core.models.capabilities import ProviderCapabilities
from lattinus_ingestion.core.models.enums import ContentFormat, Provider

ACQUIRED = datetime(2024, 6, 1, 10, 30, 0, tzinfo=UTC)
BBOX = (-44.0, -11.0, -43.0, -10.0)
PAYLOAD = b"custom-provider-payload"


class DemoConnector(CustomProvider):
    """A third-party connector: only identity, capabilities and the EODAG mapping."""

    provider = Provider.HIMAWARI9_AHI
    capabilities = ProviderCapabilities(
        provider=Provider.HIMAWARI9_AHI,
        products=["AHI_L1B"],
        formats=[ContentFormat.GEOTIFF],
        supports_cloud_cover=True,
    )


def _connector(gateway: object) -> DemoConnector:
    return DemoConnector(
        config=CustomProviderSettings(
            search_provider="cop_dataspace",
            product_type="AHI_L1B",
            cloud_cover_max=40.0,
        ),
        gateway=gateway,  # type: ignore[arg-type]
    )


def test_capabilities_are_declared() -> None:
    assert DemoConnector.capabilities.provider is Provider.HIMAWARI9_AHI
    assert ContentFormat.GEOTIFF in DemoConnector.capabilities.formats


def test_discover_maps_hits_and_forwards_filters(make_eodag_gateway, make_eodag_product) -> None:
    gateway = make_eodag_gateway(products=[make_eodag_product("DEMO-1", productType="AHI_L1B")])
    connector = _connector(gateway)

    items = asyncio.run(
        connector.discover(bbox=BBOX, datetime_range=(ACQUIRED, ACQUIRED)),
    )

    assert len(items) == 1
    item = items[0]
    assert item.provider_asset_id == "DEMO-1"
    assert item.product == "AHI_L1B"
    assert item.bbox == BBOX
    assert gateway.last_search is not None
    assert gateway.last_search["productType"] == "AHI_L1B"
    assert gateway.last_search["cloudCover"] == 40.0
    assert gateway.preferred == "cop_dataspace"


def test_map_metadata_is_deterministic_and_canonical(
    make_eodag_gateway, make_eodag_product
) -> None:
    connector = _connector(make_eodag_gateway(products=[make_eodag_product("DEMO-1")]))
    item = asyncio.run(connector.discover(bbox=BBOX))[0]

    asset_a = connector.map_metadata(item)
    asset_b = connector.map_metadata(item)

    assert asset_a.asset_id == asset_b.asset_id
    assert asset_a.provider is Provider.HIMAWARI9_AHI
    assert len(asset_a.idempotency_key) == 64
    assert asset_a.provider_asset_id == "DEMO-1"


def test_download_returns_checksum_of_staged_file(
    make_eodag_gateway, make_eodag_product, tmp_path: pathlib.Path
) -> None:
    gateway = make_eodag_gateway(products=[make_eodag_product("DEMO-1")], payload=PAYLOAD)
    connector = _connector(gateway)
    staging = tmp_path / "staging" / "payload"
    asyncio.run(connector.discover(bbox=BBOX))

    checksum = asyncio.run(connector.download("DEMO-1", str(staging)))

    assert staging.is_file()
    assert checksum == hashlib.sha256(PAYLOAD).hexdigest()
