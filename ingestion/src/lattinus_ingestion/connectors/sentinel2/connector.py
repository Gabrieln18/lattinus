"""Sentinel-2 provider connector.

Wraps an EODAG-backed search/download gateway behind the shared
:class:`~lattinus_ingestion.connectors.base.BaseConnector` contract. Everything
specific to Sentinel-2 (product type, provider, geometry/date search axes and
metadata mapping) stays in this adapter; the core vocabulary it produces is the
same for every provider.

The external gateway is injectable so the connector can be exercised offline.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Connectors
#
# File:         connector.py
# Description:  Implements the Sentinel-2 provider connector.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

import pathlib
import shutil
from datetime import UTC, datetime
from typing import Any, Protocol, runtime_checkable

from lattinus_ingestion.connectors.base import BaseConnector
from lattinus_ingestion.connectors.sentinel2.config import Sentinel2Settings
from lattinus_ingestion.core.errors import AuthenticationError, DiscoveryError, TransferError
from lattinus_ingestion.core.identity import (
    IDENTITY_REVISION,
    generate_asset_id,
    generate_idempotency_key,
)
from lattinus_ingestion.core.models.capabilities import ProviderCapabilities
from lattinus_ingestion.core.models.discovery import DiscoveredAsset, DiscoveryItem
from lattinus_ingestion.core.models.enums import ContentFormat, Provider
from lattinus_ingestion.core.models.spatial import SpatialRef


@runtime_checkable
class EodagGateway(Protocol):
    """The subset of the provider client the connector actually uses."""

    def available_providers(self) -> list[str]: ...

    def set_preferred_provider(self, name: str) -> None: ...

    def search(self, **kwargs: Any) -> Any: ...

    def download(self, product: Any, **kwargs: Any) -> Any: ...


class Sentinel2Connector(BaseConnector):
    """Connector for the Sentinel-2 MSI L2A product family."""

    provider = Provider.SENTINEL2_MSI
    capabilities = ProviderCapabilities(
        provider=Provider.SENTINEL2_MSI,
        products=["S2_MSI_L2A"],
        formats=[ContentFormat.GEOTIFF, ContentFormat.COG],
        supports_bbox=True,
        supports_datetime_range=True,
        supports_cloud_cover=True,
        requires_credentials=True,
    )

    def __init__(
        self,
        settings: Any = None,
        *,
        config: Sentinel2Settings | None = None,
        gateway: EodagGateway | None = None,
    ) -> None:
        super().__init__(settings)
        self._config = config if config is not None else Sentinel2Settings()
        self._gateway = gateway
        self._discovered: dict[str, Any] = {}

    @property
    def config(self) -> Sentinel2Settings:
        """Sentinel-2-specific configuration."""
        return self._config

    def _build_gateway(self) -> EodagGateway:
        from eodag import EODataAccessGateway

        return EODataAccessGateway()

    async def authenticate(self) -> None:
        """Configure the provider client.

        Credentials are provided to the client through its own environment/secret
        configuration; this method only selects the provider and fails fast when
        it is unknown.
        """
        try:
            if self._gateway is None:
                self._gateway = self._build_gateway()
            name = self._config.search_provider
            if name:
                self._gateway.set_preferred_provider(name)
                if name not in self._gateway.available_providers():
                    raise AuthenticationError(f"provider {name!r} is not available")
        except AuthenticationError:
            raise
        except Exception as exc:  # pragma: no cover - defensive
            raise AuthenticationError(
                f"failed to configure provider {self._config.search_provider!r}: {exc}"
            ) from exc

    async def discover(
        self,
        *,
        bbox: tuple[float, float, float, float] | None = None,
        datetime_range: tuple[datetime, datetime] | None = None,
        product: str | None = None,
        **kwargs: Any,
    ) -> list[DiscoveryItem]:
        """Search Sentinel-2 assets and return typed discovery hits."""
        await self.ensure_authenticated()
        if self._gateway is None:  # pragma: no cover - guarded by authenticate
            raise DiscoveryError("provider client is not configured")

        search_kwargs: dict[str, Any] = {
            "productType": product or self._config.product_type,
            "limit": self._config.search_limit,
        }
        if bbox is not None:
            search_kwargs["geom"] = _bbox_to_wkt(bbox)
        if datetime_range is not None:
            start, end = datetime_range
            search_kwargs["start"] = _as_utc_iso(start)
            search_kwargs["end"] = _as_utc_iso(end)
        if self._config.cloud_cover_max < 100.0:
            search_kwargs["cloudCover"] = self._config.cloud_cover_max
        search_kwargs.update(kwargs)

        try:
            products = self._gateway.search(**search_kwargs)
        except Exception as exc:
            raise DiscoveryError(
                f"discovery failed at provider {self._config.search_provider!r}: {exc}"
            ) from exc

        items: list[DiscoveryItem] = []
        for product_obj in products:
            item = self._to_discovery_item(product_obj)
            if item.provider_asset_id:
                self._discovered[item.provider_asset_id] = product_obj
            items.append(item)
        return items

    async def _fetch(self, provider_asset_id: str, destination: str) -> None:
        await self.ensure_authenticated()
        if self._gateway is None:  # pragma: no cover - guarded by authenticate
            raise TransferError("provider client is not configured")

        product_obj = self._discovered.get(provider_asset_id)
        if product_obj is None:
            raise TransferError(
                f"asset {provider_asset_id!r} was not discovered; call discover() first"
            )

        dest = pathlib.Path(destination)
        try:
            result = self._gateway.download(product_obj, output_dir=str(dest.parent))
        except Exception as exc:
            raise TransferError(f"download failed for {provider_asset_id!r}: {exc}") from exc

        produced = _first_path(result)
        if produced is None:
            raise TransferError(f"provider returned no path for {provider_asset_id!r}")
        produced_path = pathlib.Path(produced)
        if produced_path.resolve() != dest.resolve():
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(produced_path), str(dest))

    def map_metadata(self, raw_discovery: DiscoveryItem) -> DiscoveredAsset:
        """Map a Sentinel-2 discovery hit to the canonical ``DiscoveredAsset``."""
        provider_name = self.provider.value
        area = _bbox_to_canonical_area(raw_discovery.bbox) if raw_discovery.bbox else ""
        return DiscoveredAsset(
            asset_id=generate_asset_id(
                provider=provider_name,
                provider_asset_id=raw_discovery.provider_asset_id,
                product=raw_discovery.product,
                acquired_at=raw_discovery.acquired_at,
                spatial_extent=area,
            ),
            idempotency_key=generate_idempotency_key(
                provider=provider_name,
                provider_asset_id=raw_discovery.provider_asset_id,
                acquisition_revision=IDENTITY_REVISION,
                requested_product=raw_discovery.product,
                canonical_area=area,
            ),
            provider=self.provider,
            provider_asset_id=raw_discovery.provider_asset_id,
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
        """Return ``True`` when the configured provider is reachable/known."""
        try:
            if self._gateway is None:
                self._gateway = self._build_gateway()
            return self._config.search_provider in self._gateway.available_providers()
        except Exception:
            return False

    def _to_discovery_item(self, product_obj: Any) -> DiscoveryItem:
        props = dict(getattr(product_obj, "properties", None) or {})
        provider_asset_id = getattr(product_obj, "id", None) or props.get("id")
        acquired_at = _parse_datetime(
            props.get("datetime")
            or props.get("start_datetime")
            or props.get("startTimeFromAscendingNode")
        )
        source_uri = (
            props.get("downloadLink")
            or props.get("downloadUrl")
            or f"eodag://{self._config.search_provider}/{provider_asset_id}"
        )
        return DiscoveryItem(
            provider_asset_id=provider_asset_id,
            product=str(props.get("productType") or self._config.product_type),
            acquired_at=acquired_at,
            source_uri=str(source_uri),
            bbox=_extract_bbox(props),
            cloud_cover_pct=_extract_cloud_cover(props),
            format=self._config.delivered_format,
            collection=props.get("collection") or self._config.search_provider,
            provider_metadata_raw=props,
        )


def _bbox_to_wkt(bbox: tuple[float, float, float, float]) -> str:
    lon_min, lat_min, lon_max, lat_max = bbox
    ring = (
        f"{lon_min} {lat_min}, {lon_max} {lat_min}, "
        f"{lon_max} {lat_max}, {lon_min} {lat_max}, {lon_min} {lat_min}"
    )
    return f"POLYGON(({ring}))"


def _bbox_to_canonical_area(bbox: tuple[float, float, float, float]) -> str:
    lon_min, lat_min, lon_max, lat_max = bbox
    return f"{lon_min:.6f},{lat_min:.6f},{lon_max:.6f},{lat_max:.6f}"


def _as_utc_iso(moment: datetime) -> str:
    if moment.tzinfo is None:
        raise ValueError("datetime range must be timezone-aware (UTC)")
    return moment.astimezone(UTC).isoformat()


def _parse_datetime(value: Any) -> datetime:
    if isinstance(value, datetime):
        moment = value
    elif isinstance(value, str):
        moment = datetime.fromisoformat(value.replace("Z", "+00:00"))
    else:
        raise ValueError(f"unsupported acquisition timestamp: {value!r}")
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=UTC)
    return moment.astimezone(UTC)


def _extract_bbox(props: dict[str, Any]) -> tuple[float, float, float, float] | None:
    bbox = props.get("bbox")
    if isinstance(bbox, (list, tuple)) and len(bbox) == 4:
        return (float(bbox[0]), float(bbox[1]), float(bbox[2]), float(bbox[3]))
    geometry = props.get("geometry")
    if isinstance(geometry, dict):
        coords = geometry.get("coordinates")
        if coords:
            flat = _flatten_coords(coords)
            if flat:
                xs = [point[0] for point in flat]
                ys = [point[1] for point in flat]
                return (min(xs), min(ys), max(xs), max(ys))
    return None


def _flatten_coords(coords: Any) -> list[tuple[float, float]]:
    points: list[tuple[float, float]] = []
    if isinstance(coords, (list, tuple)):
        if len(coords) == 2 and all(isinstance(c, (int, float)) for c in coords):
            return [(float(coords[0]), float(coords[1]))]
        for child in coords:
            points.extend(_flatten_coords(child))
    return points


def _extract_cloud_cover(props: dict[str, Any]) -> float | None:
    value = props.get("cloudCover")
    if value is None:
        value = props.get("eo:cloud_cover")
    if value is None:
        return None
    return float(value)


def _first_path(result: Any) -> str | None:
    if isinstance(result, str):
        return result
    if isinstance(result, (list, tuple)) and result:
        return _first_path(result[0])
    return None


__all__ = ["EodagGateway", "Sentinel2Connector"]
