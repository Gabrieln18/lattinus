"""Smoke test: a third-party connector plugged in by entry point runs end to end.

Simulates a plugin distributed by another package: it is discovered through the
``lattinus.connectors`` entry-point group (no core edit) and driven through the
whole acquisition cycle — discover, stage, validate — by the production runtime.
"""

from __future__ import annotations

import asyncio
import importlib.metadata
import pathlib

import pytest
from lattinus_ingestion.catalog import QualityGateValidator
from lattinus_ingestion.connectors.base import BaseConnector
from lattinus_ingestion.connectors.custom import CustomProvider, CustomProviderSettings
from lattinus_ingestion.connectors.registry import ConnectorRegistry
from lattinus_ingestion.core.models.capabilities import ProviderCapabilities
from lattinus_ingestion.core.models.enums import AssetState, ContentFormat, Provider
from lattinus_ingestion.runtime import AcquisitionRequest, AcquisitionRuntime, StagingArea

BBOX = (-44.0, -11.0, -43.0, -10.0)


class ThirdPartyConnector(CustomProvider):
    """The connector a plugin package would ship and register."""

    provider = Provider.HIMAWARI9_AHI
    capabilities = ProviderCapabilities(
        provider=Provider.HIMAWARI9_AHI,
        products=["AHI_L1B"],
        formats=[ContentFormat.GEOTIFF],
    )


class FakeEntryPoint:
    def __init__(self, name: str, target: type[BaseConnector]) -> None:
        self.name = name
        self._target = target

    def load(self) -> type[BaseConnector]:
        return self._target


@pytest.fixture
def plugin_entry_point(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        importlib.metadata,
        "entry_points",
        lambda group=None: [FakeEntryPoint("demo_platform", ThirdPartyConnector)],
    )


def test_third_party_connector_is_discovered(plugin_entry_point) -> None:
    registry = ConnectorRegistry()

    assert "demo_platform" in registry.names()
    assert registry.get("demo_platform") is ThirdPartyConnector


def test_third_party_connector_runs_the_full_cycle(
    plugin_entry_point, tmp_path: pathlib.Path, build_tiff, make_eodag_gateway, make_eodag_product
) -> None:
    connector_type = ConnectorRegistry().get("demo_platform")
    gateway = make_eodag_gateway(
        products=[make_eodag_product("DEMO-1", productType="AHI_L1B")],
        payload=build_tiff(13),
    )
    connector = connector_type(
        config=CustomProviderSettings(search_provider="cop_dataspace", product_type="AHI_L1B"),
        gateway=gateway,
    )
    runtime = AcquisitionRuntime(
        staging=StagingArea.at(tmp_path / "staging"),
        validator=QualityGateValidator(),
    )

    acquired = asyncio.run(runtime.acquire(connector, AcquisitionRequest(bbox=BBOX)))

    assert len(acquired) == 1
    asset = acquired[0]
    assert asset.metadata.state is AssetState.VALIDATED
    assert asset.metadata.provider is Provider.HIMAWARI9_AHI
    assert asset.staging_path.is_file()
