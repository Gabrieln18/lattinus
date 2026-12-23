"""Contract test: the pluggable CustomProvider honors the connector seam.

The runtime depends on the structural ``ConnectorProtocol``. A third-party
connector is a ``CustomProvider`` subclass, so it must satisfy the same contract
as a native one — this pins that it does and that the operation natures
(async I/O vs a pure synchronous ``map_metadata``) match.
"""

from __future__ import annotations

import inspect

from lattinus_ingestion.connectors.custom import CustomProvider
from lattinus_ingestion.core.models.capabilities import ProviderCapabilities
from lattinus_ingestion.core.models.enums import ContentFormat, Provider
from lattinus_ingestion.core.protocols import ConnectorProtocol

OPERATIONS = ("authenticate", "discover", "download", "map_metadata", "health_check")


class ThirdPartyConnector(CustomProvider):
    provider = Provider.HIMAWARI9_AHI
    capabilities = ProviderCapabilities(
        provider=Provider.HIMAWARI9_AHI,
        products=["AHI_L1B"],
        formats=[ContentFormat.GEOTIFF],
    )


def test_custom_provider_satisfies_connector_protocol() -> None:
    assert isinstance(ThirdPartyConnector(), ConnectorProtocol)


def test_operations_and_their_nature() -> None:
    connector = ThirdPartyConnector()
    for name in OPERATIONS:
        assert callable(getattr(connector, name)), name

    for name in ("authenticate", "discover", "download", "health_check"):
        assert inspect.iscoroutinefunction(getattr(connector, name)), f"{name} must be async"
    assert not inspect.iscoroutinefunction(connector.map_metadata)
