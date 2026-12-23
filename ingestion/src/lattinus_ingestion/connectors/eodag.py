"""Shared EODAG-backed plumbing for provider connectors.

Every connector whose provider is reached through the ``eodag`` framework shares
the same mechanics: configure the provider client, translate Lattinus discovery
filters into an EODAG search, map the provider's hits into the canonical
vocabulary, fetch the bytes and answer a health check. That invariant lives here,
so a concrete connector — a native one such as Sentinel-2, or a third-party
``CustomProvider`` — supplies only its provider identity, capabilities and the
EODAG mapping (provider name, product type, delivered format).

``eodag`` itself is an optional plugin, imported lazily inside
:meth:`EodagConnector._build_gateway`; importing this module never requires it.
The provider client is injectable so every connector is testable offline.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Connectors
#
# File:         eodag.py
# Description:  Shared EODAG-backed connector mechanics and helpers.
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
from lattinus_ingestion.core.config import Settings
from lattinus_ingestion.core.errors import AuthenticationError, DiscoveryError, TransferError
from lattinus_ingestion.core.identity import (
    IDENTITY_REVISION,
    generate_asset_id,
    generate_idempotency_key,
)
from lattinus_ingestion.core.models.discovery import DiscoveredAsset, DiscoveryItem
from lattinus_ingestion.core.models.enums import ContentFormat
from lattinus_ingestion.core.models.spatial import SpatialRef


@runtime_checkable
class EodagGateway(Protocol):
    """The subset of the provider client the connectors actually use."""

    def available_providers(self) -> list[str]: ...

    def set_preferred_provider(self, name: str) -> None: ...

    def search(self, **kwargs: Any) -> Any: ...

    def download(self, product: Any, **kwargs: Any) -> Any: ...


class EodagConnectorConfig(Protocol):
    """The mapping a connector declares to drive an EODAG provider.

    Both a native connector's settings and a plugin's :class:`CustomProvider`
    settings satisfy this shape, so :class:`EodagConnector` stays agnostic of the
    concrete configuration class.
    """

    search_provider: str
    product_type: str
    search_limit: int
    cloud_cover_max: float
    delivered_format: ContentFormat


class EodagConnector(BaseConnector):
    """``BaseConnector`` implementation backed by an EODAG provider client.

    Subclasses declare :attr:`provider` and :attr:`capabilities` and pass their
    mapping as ``config``. The five operations are implemented generically here;
    a subclass adds no provider-specific plumbing.
    """

    def __init__(
        self,
        settings: Settings | None = None,
        *,
        config: EodagConnectorConfig,
        gateway: EodagGateway | None = None,
    ) -> None:
        super().__init__(settings)
        self._config = config
        self._gateway = gateway
        self._discovered: dict[str, Any] = {}

    @property
    def config(self) -> EodagConnectorConfig:
        """The EODAG mapping of this connector."""
        return self._config

    def _build_gateway(self) -> EodagGateway:
        from eodag import EODataAccessGateway

        return EODataAccessGateway()

    async def authenticate(self) -> None:
        """Configure the provider client.

        Credentials are supplied to the client through its own environment/secret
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
        """Search the provider and return typed discovery hits."""
        await self.ensure_authenticated()
        if self._gateway is None:  # pragma: no cover - guarded by authenticate
            raise DiscoveryError("provider client is not configured")

        search_kwargs: dict[str, Any] = {
            "productType": product or self._config.product_type,
            "limit": self._config.search_limit,
        }
        if bbox is not None:
            search_kwargs["geom"] = bbox_to_wkt(bbox)
        if datetime_range is not None:
            start, end = datetime_range
            search_kwargs["start"] = as_utc_iso(start)
            search_kwargs["end"] = as_utc_iso(end)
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

        produced = first_path(result)
        if produced is None:
            raise TransferError(f"provider returned no path for {provider_asset_id!r}")
        produced_path = pathlib.Path(produced)
        if produced_path.resolve() != dest.resolve():
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(produced_path), str(dest))

    def map_metadata(self, raw_discovery: DiscoveryItem) -> DiscoveredAsset:
        """Map a provider hit to the canonical ``DiscoveredAsset``."""
        provider_name = self.provider.value
        area = bbox_to_canonical_area(raw_discovery.bbox) if raw_discovery.bbox else ""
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
        acquired_at = parse_datetime(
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
            bbox=extract_bbox(props),
            cloud_cover_pct=extract_cloud_cover(props),
            format=self._config.delivered_format,
            collection=props.get("collection") or self._config.search_provider,
            provider_metadata_raw=props,
        )


def bbox_to_wkt(bbox: tuple[float, float, float, float]) -> str:
    """Render a WGS84 bbox as a WKT polygon ring."""
    lon_min, lat_min, lon_max, lat_max = bbox
    ring = (
        f"{lon_min} {lat_min}, {lon_max} {lat_min}, "
        f"{lon_max} {lat_max}, {lon_min} {lat_max}, {lon_min} {lat_min}"
    )
    return f"POLYGON(({ring}))"


def bbox_to_canonical_area(bbox: tuple[float, float, float, float]) -> str:
    """Render a WGS84 bbox as the canonical identity area (6 dp)."""
    lon_min, lat_min, lon_max, lat_max = bbox
    return f"{lon_min:.6f},{lat_min:.6f},{lon_max:.6f},{lat_max:.6f}"


def as_utc_iso(moment: datetime) -> str:
    """Render a timezone-aware datetime as a UTC ISO 8601 string."""
    if moment.tzinfo is None:
        raise ValueError("datetime range must be timezone-aware (UTC)")
    return moment.astimezone(UTC).isoformat()


def parse_datetime(value: Any) -> datetime:
    """Parse a provider timestamp (datetime or ISO string) into UTC."""
    if isinstance(value, datetime):
        moment = value
    elif isinstance(value, str):
        moment = datetime.fromisoformat(value.replace("Z", "+00:00"))
    else:
        raise ValueError(f"unsupported acquisition timestamp: {value!r}")
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=UTC)
    return moment.astimezone(UTC)


def extract_bbox(props: dict[str, Any]) -> tuple[float, float, float, float] | None:
    """Extract a WGS84 bbox from provider properties (bbox or geometry)."""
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


def extract_cloud_cover(props: dict[str, Any]) -> float | None:
    """Extract cloud cover (0-100) from provider properties, if present."""
    value = props.get("cloudCover")
    if value is None:
        value = props.get("eo:cloud_cover")
    if value is None:
        return None
    return float(value)


def first_path(result: Any) -> str | None:
    """Return the first path-like value in a provider download result."""
    if isinstance(result, str):
        return result
    if isinstance(result, (list, tuple)) and result:
        return first_path(result[0])
    return None


__all__ = [
    "EodagConnector",
    "EodagConnectorConfig",
    "EodagGateway",
    "as_utc_iso",
    "bbox_to_canonical_area",
    "bbox_to_wkt",
    "extract_bbox",
    "extract_cloud_cover",
    "first_path",
    "parse_datetime",
]
