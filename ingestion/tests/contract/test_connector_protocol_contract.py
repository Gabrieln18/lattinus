"""Contract test: the Sentinel-2 connector honors the connector seam.

The runtime depends on the structural ``ConnectorProtocol`` (five operations),
not on a concrete adapter. This test pins that the adapter satisfies the
contract and declares its capabilities, so a signature drift is caught at the
contract gate.
"""

from __future__ import annotations

import inspect

from lattinus_ingestion.connectors.sentinel2 import Sentinel2Connector
from lattinus_ingestion.core.models import Provider, ProviderCapabilities
from lattinus_ingestion.core.protocols import ConnectorProtocol

OPERATIONS = ("authenticate", "discover", "download", "map_metadata", "health_check")


def test_connector_satisfies_protocol() -> None:
    connector = Sentinel2Connector()
    assert isinstance(connector, ConnectorProtocol)


def test_connector_declares_capabilities() -> None:
    assert isinstance(Sentinel2Connector.capabilities, ProviderCapabilities)
    assert Sentinel2Connector.capabilities.provider is Provider.SENTINEL2_MSI


def test_operations_and_their_nature() -> None:
    connector = Sentinel2Connector()
    for name in OPERATIONS:
        assert callable(getattr(connector, name)), name

    # I/O operations are async; metadata mapping is a pure, synchronous step.
    for name in ("authenticate", "discover", "download", "health_check"):
        fn = getattr(connector, name)
        assert inspect.iscoroutinefunction(fn), f"{name} must be async"
    assert not inspect.iscoroutinefunction(connector.map_metadata)
