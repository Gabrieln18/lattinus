"""Unit tests for the connector registry (registration and entry-point discovery)."""

from __future__ import annotations

import importlib.metadata

import pytest
from lattinus_ingestion.connectors.base import BaseConnector
from lattinus_ingestion.connectors.registry import (
    ConnectorRegistry,
    get_connector,
)
from lattinus_ingestion.connectors.sentinel2 import Sentinel2Connector
from lattinus_ingestion.core.errors import ConnectorNotFoundError

BBOX = (-44.0, -11.0, -43.0, -10.0)


class _ConnectorA(BaseConnector):
    """Minimal connector class; the registry only classifies, never instantiates."""


class FakeEntryPoint:
    """Stand-in for importlib.metadata.EntryPoint (name + lazy load)."""

    def __init__(self, name: str, target: type[BaseConnector]) -> None:
        self.name = name
        self._target = target

    def load(self) -> type[BaseConnector]:
        return self._target


def test_native_connector_is_discoverable_by_entry_point() -> None:
    registry = ConnectorRegistry()

    assert "sentinel2_msi" in registry.names()
    assert registry.get("sentinel2_msi") is Sentinel2Connector


def test_native_connector_is_reachable_through_the_default_registry() -> None:
    assert get_connector("sentinel2_msi") is Sentinel2Connector


def test_register_and_get_without_touching_the_core() -> None:
    registry = ConnectorRegistry()
    registry.register("connector_a", _ConnectorA)

    assert "connector_a" in registry.names()
    assert registry.get("connector_a") is _ConnectorA


def test_third_party_entry_point_is_discovered(monkeypatch: pytest.MonkeyPatch) -> None:
    registry = ConnectorRegistry()
    monkeypatch.setattr(
        importlib.metadata,
        "entry_points",
        lambda group=None: [FakeEntryPoint("demo_platform", _ConnectorA)],
    )

    assert registry.names() == ["demo_platform"]
    assert registry.get("demo_platform") is _ConnectorA


def test_explicit_registration_overrides_entry_point(monkeypatch: pytest.MonkeyPatch) -> None:
    registry = ConnectorRegistry()
    monkeypatch.setattr(
        importlib.metadata,
        "entry_points",
        lambda group=None: [FakeEntryPoint("demo", Sentinel2Connector)],
    )
    registry.register("demo", _ConnectorA)

    assert registry.get("demo") is _ConnectorA


def test_unknown_name_raises() -> None:
    with pytest.raises(ConnectorNotFoundError):
        ConnectorRegistry().get("does_not_exist")


def test_non_connector_type_is_rejected() -> None:
    with pytest.raises(TypeError):
        ConnectorRegistry().register("bad", object)  # type: ignore[arg-type]
