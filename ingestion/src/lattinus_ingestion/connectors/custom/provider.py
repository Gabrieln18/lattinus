"""The pluggable ``CustomProvider`` connector.

A third-party developer adds a provider to Lattinus — beyond the native
connectors — without editing the core: subclass :class:`CustomProvider`, declare
its :attr:`provider` (an existing ``Provider`` member) and :attr:`capabilities`,
and register the class through the ``lattinus.connectors`` entry-point group (see
:mod:`lattinus_ingestion.connectors.registry`). The five connector operations are
provided generically over ``eodag`` by
:class:`~lattinus_ingestion.connectors.eodag.EodagConnector`; the plugin supplies
only its EODAG mapping through :class:`CustomProviderSettings`.

Example::

    from lattinus_ingestion.connectors.custom import CustomProvider, CustomProviderSettings
    from lattinus_ingestion.core.models.capabilities import ProviderCapabilities
    from lattinus_ingestion.core.models.enums import Provider

    class MyPlatformConnector(CustomProvider):
        provider = Provider.HIMAWARI9_AHI
        capabilities = ProviderCapabilities(provider=Provider.HIMAWARI9_AHI, products=["AHI_L1B"])

    # packaging: [project.entry-points."lattinus.connectors"]
    #   my_platform = "my_plugin.connector:MyPlatformConnector"

The provider identity stays a closed-enum member: a genuinely new platform is an
additive change to the ``Provider`` enum, reviewed once, never widened at
runtime.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Connectors
#
# File:         provider.py
# Description:  Defines the pluggable CustomProvider connector base.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

from typing import ClassVar

from lattinus_ingestion.connectors.custom.config import CustomProviderSettings
from lattinus_ingestion.connectors.eodag import EodagConnector, EodagGateway
from lattinus_ingestion.core.config import Settings
from lattinus_ingestion.core.models.capabilities import ProviderCapabilities
from lattinus_ingestion.core.models.enums import Provider


class CustomProvider(EodagConnector):
    """Base for third-party, EODAG-backed provider connectors.

    A plugin subclasses this and declares ``provider`` and ``capabilities``; the
    generic connector behaviour is inherited unchanged. Use
    :class:`CustomProviderSettings` (``LATTINUS_CUSTOM_*``) for the EODAG mapping.
    """

    provider: ClassVar[Provider]
    capabilities: ClassVar[ProviderCapabilities]

    def __init__(
        self,
        settings: Settings | None = None,
        *,
        config: CustomProviderSettings | None = None,
        gateway: EodagGateway | None = None,
    ) -> None:
        super().__init__(
            settings,
            config=config if config is not None else CustomProviderSettings(),
            gateway=gateway,
        )

    @property
    def config(self) -> CustomProviderSettings:
        """The EODAG mapping of this pluggable connector."""
        return self._config  # type: ignore[return-value]


__all__ = ["CustomProvider"]
