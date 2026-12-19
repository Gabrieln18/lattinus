"""The runtime must drive any connector that satisfies the structural seam.

This is the contract the milestone depends on: the runtime uses only the
five-operation structural protocol, so a connector that implements it — however
minimal — runs through the cycle unchanged.
"""

from __future__ import annotations

import asyncio
import hashlib
import pathlib
from datetime import UTC, datetime
from typing import Any

from lattinus_ingestion.core.models.capabilities import ProviderCapabilities
from lattinus_ingestion.core.models.discovery import DiscoveredAsset, DiscoveryItem
from lattinus_ingestion.core.models.enums import AssetState, Provider
from lattinus_ingestion.core.protocols import ConnectorProtocol
from lattinus_ingestion.runtime import AcquisitionRuntime, RunContext, StagingArea

ACQUIRED_AT = datetime(2024, 6, 1, tzinfo=UTC)
PAYLOAD = b"minimal-stub-payload"


class MinimalConnector:
    """A connector that implements the seam and nothing else."""

    capabilities = ProviderCapabilities(
        provider=Provider.SENTINEL2_MSI,
        products=["STUB"],
        requires_credentials=False,
    )

    async def authenticate(self) -> None:
        return None

    async def discover(self, **kwargs: Any) -> list[DiscoveryItem]:
        return [
            DiscoveryItem(
                provider_asset_id="stub-1",
                product="STUB",
                acquired_at=ACQUIRED_AT,
                source_uri="stub://1",
            )
        ]

    async def download(self, provider_asset_id: str, staging_path: str) -> str:
        target = pathlib.Path(staging_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(PAYLOAD)
        return hashlib.sha256(PAYLOAD).hexdigest()

    def map_metadata(self, raw_discovery: DiscoveryItem) -> DiscoveredAsset:
        from lattinus_ingestion.core.identity import (
            IDENTITY_REVISION,
            generate_asset_id,
            generate_idempotency_key,
        )

        return DiscoveredAsset(
            asset_id=generate_asset_id(
                provider=self.capabilities.provider.value,
                provider_asset_id=raw_discovery.provider_asset_id,
                product=raw_discovery.product,
                acquired_at=raw_discovery.acquired_at,
                spatial_extent="",
            ),
            idempotency_key=generate_idempotency_key(
                provider=self.capabilities.provider.value,
                provider_asset_id=raw_discovery.provider_asset_id,
                acquisition_revision=IDENTITY_REVISION,
                requested_product=raw_discovery.product,
                canonical_area="",
            ),
            provider=self.capabilities.provider,
            provider_asset_id=raw_discovery.provider_asset_id,
            product=raw_discovery.product,
            acquired_at=raw_discovery.acquired_at,
            source_uri=raw_discovery.source_uri,
        )

    async def health_check(self) -> bool:
        return True


def test_minimal_connector_satisfies_the_protocol() -> None:
    assert isinstance(MinimalConnector(), ConnectorProtocol)


def test_runtime_runs_against_a_structural_stub(tmp_path: pathlib.Path) -> None:
    staging = StagingArea.at(tmp_path / "staging")
    runtime = AcquisitionRuntime(
        context=RunContext.create(staging.root),
        staging=staging,
    )

    results = asyncio.run(runtime.acquire(MinimalConnector()))

    assert len(results) == 1
    assert results[0].metadata.state is AssetState.STAGED
    assert results[0].checksum == hashlib.sha256(PAYLOAD).hexdigest()
