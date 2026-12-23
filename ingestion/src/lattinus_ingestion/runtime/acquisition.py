"""The acquisition cycle: discover, transfer, stage and compose the record.

This is the operational heart of the layer, and it is deliberately plain: the
runtime depends only on the connector seam and the shared vocabulary, so the same
cycle runs under a test, a script or an orchestrator without change. It drives
the connector through the five-operation contract, paces and retries the provider
calls, stages the bytes and composes the full acquisition record — attaching the
staging-time fields (checksum, size, state, run and correlation identifiers) that
do not exist at discovery time.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Runtime
#
# File:         acquisition.py
# Description:  Implements the acquisition cycle (discover, stage, compose).
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

import dataclasses
import pathlib
from datetime import UTC, datetime

import structlog

from lattinus_ingestion.catalog.quality.quarantine import QuarantineStore
from lattinus_ingestion.core.config import Settings
from lattinus_ingestion.core.errors import StorageError, ValidationError
from lattinus_ingestion.core.models.artifact import StagedArtifact
from lattinus_ingestion.core.models.asset import AcquisitionMetadata
from lattinus_ingestion.core.models.discovery import DiscoveredAsset, DiscoveryItem
from lattinus_ingestion.core.models.enums import AssetState, ContentFormat
from lattinus_ingestion.core.models.quality import ValidationReport
from lattinus_ingestion.core.models.storage import PersistRequest, PersistResult
from lattinus_ingestion.core.protocols import (
    ConnectorProtocol,
    StoragePortProtocol,
    ValidatorProtocol,
)
from lattinus_ingestion.core.states import assert_can_transition
from lattinus_ingestion.runtime.context import RunContext
from lattinus_ingestion.runtime.ratelimit import RateLimiter
from lattinus_ingestion.runtime.retry import RetryPolicy
from lattinus_ingestion.runtime.staging import StagingArea, sha256_file

log = structlog.get_logger("lattinus_ingestion.runtime.acquisition")

DEFAULT_PAYLOAD_NAME = "payload"
DEFAULT_CONTENT_TYPE = "application/octet-stream"

# Canonical format -> content type advertised to the storage boundary.
_CONTENT_TYPES: dict[ContentFormat, str] = {
    ContentFormat.GEOTIFF: "image/tiff",
    ContentFormat.COG: "image/tiff",
    ContentFormat.HDF5: "application/x-hdf5",
    ContentFormat.NETCDF: "application/x-netcdf",
    ContentFormat.SLC: DEFAULT_CONTENT_TYPE,
}


@dataclasses.dataclass(frozen=True)
class AcquisitionRequest:
    """Provider-agnostic discovery filters for one run."""

    bbox: tuple[float, float, float, float] | None = None
    datetime_range: tuple[datetime, datetime] | None = None
    product: str | None = None


@dataclasses.dataclass(frozen=True)
class AcquiredAsset:
    """A staged asset with the full acquisition record composed for it."""

    metadata: AcquisitionMetadata
    staging_path: pathlib.Path
    checksum: str
    deduplicated: bool = False


class AcquisitionRuntime:
    """Runs the acquisition cycle against any connector implementing the seam."""

    def __init__(
        self,
        *,
        settings: Settings | None = None,
        context: RunContext | None = None,
        staging: StagingArea | None = None,
        retry: RetryPolicy | None = None,
        rate_limiter: RateLimiter | None = None,
        validator: ValidatorProtocol | None = None,
        quarantine: QuarantineStore | None = None,
        storage: StoragePortProtocol | None = None,
        skip_staged: bool = True,
    ) -> None:
        self._settings = settings if settings is not None else Settings()
        self._context = (
            context if context is not None else RunContext.create(self._settings.staging_dir)
        )
        self._staging = (
            staging if staging is not None else StagingArea.at(self._context.staging_root)
        )
        self._retry = retry if retry is not None else RetryPolicy.from_settings(self._settings)
        self._rate_limiter = rate_limiter if rate_limiter is not None else RateLimiter()
        self._validator = validator
        self._quarantine = quarantine
        self._storage = storage
        self._skip_staged = skip_staged

    @property
    def settings(self) -> Settings:
        """Layer configuration in effect for this runtime."""
        return self._settings

    @property
    def context(self) -> RunContext:
        """The run context whose identifiers travel with every asset."""
        return self._context

    @property
    def staging(self) -> StagingArea:
        """The staging area backing this run."""
        return self._staging

    @property
    def storage(self) -> StoragePortProtocol | None:
        """The storage boundary in effect, when one was injected."""
        return self._storage

    async def discover(
        self,
        connector: ConnectorProtocol,
        request: AcquisitionRequest | None = None,
    ) -> list[DiscoveryItem]:
        """Authenticate once, then run paced, retried discovery."""
        resolved = request if request is not None else AcquisitionRequest()
        await self._pace(connector)
        await connector.authenticate()
        await self._pace(connector)
        items = await self._retry.run(
            lambda: connector.discover(
                bbox=resolved.bbox,
                datetime_range=resolved.datetime_range,
                product=resolved.product,
            )
        )
        log.info(
            "discovery.completed",
            provider=connector.capabilities.provider.value,
            run_id=self._context.run_id,
            count=len(items),
        )
        return items

    async def stage(
        self,
        connector: ConnectorProtocol,
        item: DiscoveryItem,
    ) -> AcquiredAsset:
        """Canonicalize a hit, stage its bytes and compose the full record."""
        discovered = connector.map_metadata(item)
        target = self._staging.file_for(discovered.asset_id, DEFAULT_PAYLOAD_NAME)

        if self._skip_staged and self._staging.is_staged(target):
            checksum = sha256_file(target)
            deduplicated = True
        else:
            await self._pace(connector)
            await connector.authenticate()
            source_id = discovered.provider_asset_id or str(discovered.asset_id)
            checksum = await self._retry.run(lambda: connector.download(source_id, str(target)))
            deduplicated = False

        metadata = self._compose(discovered, target, checksum)
        log.info(
            "asset.staged",
            provider=discovered.provider.value,
            asset_id=str(discovered.asset_id),
            run_id=self._context.run_id,
            deduplicated=deduplicated,
            size_bytes=metadata.size_bytes,
        )
        return AcquiredAsset(
            metadata=metadata,
            staging_path=target,
            checksum=checksum,
            deduplicated=deduplicated,
        )

    async def acquire(
        self,
        connector: ConnectorProtocol,
        request: AcquisitionRequest | None = None,
    ) -> list[AcquiredAsset]:
        """Run the whole cycle: discover, stage every hit, validate, then persist.

        Validation runs only when a validator was injected; persistence runs only
        when a storage boundary was injected *and* the asset passed the gate, so
        a staging-only runtime (discovery probes, low-level tests) keeps its
        previous behaviour — a rejected or unvalidated asset never reaches Bronze.
        """
        items = await self.discover(connector, request)
        acquired = [await self.stage(connector, item) for item in items]
        if self._validator is not None:
            for asset in acquired:
                report = self.validate(asset)
                if self._storage is not None and report.passed:
                    await self.persist(asset, report=report)
        return acquired

    def validate(self, acquired: AcquiredAsset) -> ValidationReport:
        """Run the quality gate over a staged asset and advance its state.

        A passed report moves the asset to ``VALIDATED``; a retryable failure to
        ``RETRYING``; a definitive or invalid failure to ``QUARANTINED``, where
        it is retained by the quarantine store when one is configured. The
        transition is asserted against the state machine.
        """
        if self._validator is None:
            raise ValidationError(
                "no quality-gate validator configured",
                asset_id=str(acquired.metadata.asset_id),
            )
        artifact = StagedArtifact(
            metadata=acquired.metadata,
            staging_path=str(acquired.staging_path),
            checksum=acquired.checksum,
        )
        report = self._validator.validate(artifact)
        target = self._resolve_state(report)
        assert_can_transition(acquired.metadata.state, target)
        acquired.metadata.state = target

        if report.passed:
            log.info(
                "asset.validated",
                provider=acquired.metadata.provider.value,
                asset_id=str(acquired.metadata.asset_id),
                run_id=self._context.run_id,
            )
        else:
            reason = "; ".join(check.message for check in report.blocking_failures)
            log.warning(
                "asset.retrying" if report.retryable else "asset.quarantined",
                provider=acquired.metadata.provider.value,
                asset_id=str(acquired.metadata.asset_id),
                run_id=self._context.run_id,
                reason=reason,
            )
            if self._quarantine is not None:
                self._quarantine.record(artifact, report)
        return report

    async def persist(
        self,
        acquired: AcquiredAsset,
        report: ValidationReport | None = None,
    ) -> PersistResult:
        """Persist a validated asset in Bronze through the storage boundary.

        Only an asset in ``VALIDATED`` reaches Bronze: the runtime builds the
        ``persist_bronze`` request from the composed acquisition record and the
        gate's report, then maps the storage outcome onto the state machine — a
        success to ``PERSISTED``, a retryable failure to ``RETRYING`` and a
        definitive failure to ``FAILED``. The runtime never touches the storage
        backend directly; it depends only on the seam.
        """
        if self._storage is None:
            raise StorageError(
                "no storage boundary configured",
                asset_id=str(acquired.metadata.asset_id),
            )
        metadata = acquired.metadata
        if metadata.state is not AssetState.VALIDATED:
            raise StorageError(
                "only a VALIDATED asset may be persisted",
                asset_id=str(metadata.asset_id),
            )
        if metadata.format is None:
            raise StorageError(
                "asset format is required to persist",
                asset_id=str(metadata.asset_id),
            )

        request = PersistRequest(
            asset_id=metadata.asset_id,
            provider_asset_id=metadata.provider_asset_id,
            idempotency_key=metadata.idempotency_key,
            provider=metadata.provider,
            acquired_at=metadata.acquired_at,
            content_ref=str(acquired.staging_path),
            content_type=_CONTENT_TYPES[metadata.format],
            format=metadata.format,
            size_bytes=metadata.size_bytes
            if metadata.size_bytes is not None
            else acquired.staging_path.stat().st_size,
            checksum=acquired.checksum,
            metadata=metadata,
            correlation_id=metadata.correlation_id,
            quality_report=report,
        )
        result = await self._storage.persist_bronze(request)

        if result.success:
            target = AssetState.PERSISTED
        elif result.retryable:
            target = AssetState.RETRYING
        else:
            target = AssetState.FAILED
        assert_can_transition(metadata.state, target)
        metadata.state = target

        if result.success:
            log.info(
                "asset.persisted",
                provider=metadata.provider.value,
                asset_id=str(metadata.asset_id),
                run_id=self._context.run_id,
                storage_uri=result.storage_uri,
                deduplicated=result.deduplicated,
            )
        else:
            log.warning(
                "asset.persistence_failed",
                provider=metadata.provider.value,
                asset_id=str(metadata.asset_id),
                run_id=self._context.run_id,
                error_code=result.error_code.value if result.error_code else None,
                retryable=result.retryable,
            )
        return result

    @staticmethod
    def _resolve_state(report: ValidationReport) -> AssetState:
        """Map a quality report to the asset's next operational state."""
        if report.passed:
            return AssetState.VALIDATED
        if report.retryable:
            return AssetState.RETRYING
        return AssetState.QUARANTINED

    async def _pace(self, connector: ConnectorProtocol) -> None:
        await self._rate_limiter.acquire(connector.capabilities.provider)

    def _compose(
        self,
        discovered: DiscoveredAsset,
        staging_path: pathlib.Path,
        checksum: str,
    ) -> AcquisitionMetadata:
        """Attach the staging-time fields to a discovered asset."""
        return AcquisitionMetadata(
            asset_id=discovered.asset_id,
            idempotency_key=discovered.idempotency_key,
            provider=discovered.provider,
            provider_asset_id=discovered.provider_asset_id,
            product=discovered.product,
            acquired_at=discovered.acquired_at,
            ingested_at=datetime.now(UTC),
            storage_checksum=checksum,
            source_uri=discovered.source_uri,
            run_id=self._context.run_id,
            correlation_id=self._context.correlation_id,
            state=AssetState.STAGED,
            format=discovered.format,
            size_bytes=staging_path.stat().st_size,
            spatial_ref=discovered.spatial_ref,
            processing_time=discovered.processing_time,
            cloud_cover_pct=discovered.cloud_cover_pct,
            collection=discovered.collection,
            tags=discovered.tags,
            provider_metadata_raw=discovered.provider_metadata_raw,
        )


__all__ = ["AcquiredAsset", "AcquisitionRequest", "AcquisitionRuntime"]
