"""Connector registry: register and discover pluggable provider connectors.

A connector is a :class:`~lattinus_ingestion.connectors.base.BaseConnector`
subclass. Native connectors and third-party plugins are discovered the same way
— through Python entry points in the ``lattinus.connectors`` group — so a plugin
added by another distribution is picked up without editing the core. Explicit
programmatic registration (``register``) is also supported, mainly for tests and
for embedding.

Discovery does not import plugin code: entry points are enumerated by name and a
plugin is imported only when it is loaded for a specific connector, so a broken
or uninstalled plugin never blocks the registry.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Connectors
#
# File:         registry.py
# Description:  Registers and discovers provider connectors (entry points).
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

import importlib.metadata

from lattinus_ingestion.connectors.base import BaseConnector
from lattinus_ingestion.core.errors import ConnectorNotFoundError

ENTRY_POINT_GROUP = "lattinus.connectors"
"""Entry-point group a connector registers itself under."""


class ConnectorRegistry:
    """Resolves a connector name to its ``BaseConnector`` subclass.

    Names come from two sources: explicit registrations and the entry points of
    the configured group. An explicit registration overrides a same-named entry
    point.
    """

    def __init__(self, *, group: str = ENTRY_POINT_GROUP) -> None:
        self._group = group
        self._registered: dict[str, type[BaseConnector]] = {}

    @property
    def group(self) -> str:
        """Entry-point group this registry discovers."""
        return self._group

    def register(self, name: str, connector_type: type[BaseConnector]) -> None:
        """Register *connector_type* under *name*, overriding a same-named entry point."""
        _validate(name, connector_type)
        self._registered[name] = connector_type

    def entry_points(self) -> list[importlib.metadata.EntryPoint]:
        """Return the connector entry points of the configured group."""
        return list(importlib.metadata.entry_points(group=self._group))

    def names(self) -> list[str]:
        """Return the sorted names available, without importing any plugin."""
        return sorted({*self._registered, *(ep.name for ep in self.entry_points())})

    def get(self, name: str) -> type[BaseConnector]:
        """Return the connector class registered/exposed as *name*.

        Raises:
            ConnectorNotFoundError: when no registration or entry point matches.
        """
        if name in self._registered:
            return self._registered[name]
        for entry_point in self.entry_points():
            if entry_point.name == name:
                connector_type = entry_point.load()
                _validate(name, connector_type)
                return connector_type
        raise ConnectorNotFoundError(
            f"no connector registered under {name!r} (group {self._group!r}); "
            f"available: {self.names()}"
        )


def _validate(name: str, connector_type: object) -> None:
    if not isinstance(connector_type, type) or not issubclass(connector_type, BaseConnector):
        raise TypeError(
            f"connector {name!r} must be a BaseConnector subclass, got {connector_type!r}"
        )


_default_registry = ConnectorRegistry()


def register_connector(name: str, connector_type: type[BaseConnector]) -> None:
    """Register *connector_type* under *name* in the default registry."""
    _default_registry.register(name, connector_type)


def available_connectors() -> list[str]:
    """Return the sorted connector names available in the default registry."""
    return _default_registry.names()


def get_connector(name: str) -> type[BaseConnector]:
    """Return the connector class for *name* from the default registry."""
    return _default_registry.get(name)


__all__ = [
    "ENTRY_POINT_GROUP",
    "ConnectorRegistry",
    "available_connectors",
    "get_connector",
    "register_connector",
]
