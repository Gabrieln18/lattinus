"""Reference storage adapter: a local, offline stand-in for the managed storage.

The Ingestion layer persists in Bronze exclusively through the storage contract
(``persist_bronze``), never through a direct bucket client. This adapter is the
concrete implementation used while the Lattinus SDK is not yet wired: it keeps
the same contract, so the runtime, the tests and the contract gate run offline
and a real SDK drops in later behind the very same Protocol.

Guarantees it reproduces from the contract:
- one asset per ``idempotency_key`` (a repeat call returns the same result and is
  flagged ``deduplicated``);
- the write is atomic from the consumer's point of view (temporary file +
  rename), so a partial write is never visible;
- the storage chooses layout and the logical URI — never exposed to the caller;
- the ``asset.bronze.persisted`` event is emitted only after a successful write.

Scope note: this is a single-writer reference adapter — concurrency control
across processes is the real SDK's job, not this stand-in's.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Storage Adapter
#
# File:         local.py
# Description:  Implements persist_bronze against a local Bronze root.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

import os
import pathlib
import shutil
from datetime import UTC, datetime
from uuid import uuid4

import structlog

from lattinus_ingestion.core.models.enums import AssetTier, StorageErrorCode
from lattinus_ingestion.core.models.event import AssetBronzePersistedEvent
from lattinus_ingestion.core.models.storage import PersistRequest, PersistResult

log = structlog.get_logger("lattinus_ingestion.storage_adapter.local")

BRONZE_PREFIX = "bronze"
RESULT_FILE = "result.json"
EVENT_FILE = "event.json"

# Logical URI scheme; the physical layout stays behind the boundary.
URI_SCHEME = "lattinus"


class LocalStorageAdapter:
    """``StoragePortProtocol`` implementation over a local Bronze root.

    One directory per ``idempotency_key`` under ``<root>/bronze/`` holds the
    persisted payload, the ``result.json`` (the idempotency record) and the
    ``event.json`` (the ``asset.bronze.persisted`` payload).
    """

    def __init__(self, *, root: str | pathlib.Path) -> None:
        self._root = pathlib.Path(root)

    @classmethod
    def at(cls, root: str | pathlib.Path) -> LocalStorageAdapter:
        """Build an adapter rooted at *root* (not created until first write)."""
        return cls(root=root)

    @property
    def root(self) -> pathlib.Path:
        """Bronze root backing this adapter."""
        return self._root

    async def persist_bronze(self, request: PersistRequest) -> PersistResult:
        """Persist the asset in Bronze, idempotent by ``request.idempotency_key``.

        A repeat call with the same key returns the stored result flagged
        ``deduplicated``. A missing or unreadable content reference fails with a
        non-retryable ``INVALID_REQUEST``; an I/O failure maps to the retryable
        ``UNAVAILABLE``.
        """
        target_dir = self._root / BRONZE_PREFIX / request.idempotency_key
        result_file = target_dir / RESULT_FILE

        if result_file.is_file():
            stored = PersistResult.model_validate_json(result_file.read_text(encoding="utf-8"))
            log.info(
                "storage.deduplicated",
                idempotency_key=request.idempotency_key,
                storage_uri=stored.storage_uri,
            )
            return stored.model_copy(update={"deduplicated": True})

        source = pathlib.Path(request.content_ref)
        if not source.is_file():
            log.warning(
                "storage.invalid_request",
                idempotency_key=request.idempotency_key,
                content_ref=request.content_ref,
            )
            return PersistResult.fail(
                error_code=StorageErrorCode.INVALID_REQUEST,
                error=f"content reference not found: {request.content_ref}",
            )

        try:
            target_dir.mkdir(parents=True, exist_ok=True)
            object_path = target_dir / source.name
            self._atomic_copy(source, object_path)

            written_at = datetime.now(UTC)
            event_id = uuid4().hex
            storage_asset_id = f"{BRONZE_PREFIX}-{request.idempotency_key}"
            storage_uri = f"{URI_SCHEME}://{BRONZE_PREFIX}/{request.idempotency_key}/{source.name}"

            result = PersistResult.ok(
                storage_asset_id=storage_asset_id,
                storage_uri=storage_uri,
                written_at=written_at,
                event_id=event_id,
            )
            event = AssetBronzePersistedEvent(
                event_id=event_id,
                occurred_at=written_at,
                asset_id=request.asset_id,
                provider_asset_id=request.provider_asset_id,
                idempotency_key=request.idempotency_key,
                storage_asset_id=storage_asset_id,
                storage_uri=storage_uri,
                provider=request.provider,
                correlation_id=request.correlation_id,
            )
            # Event is written before the idempotency record: the record is the
            # commit marker, so a crash mid-write is retried, never half-confirmed.
            (target_dir / EVENT_FILE).write_text(event.model_dump_json(indent=2), encoding="utf-8")
            result_file.write_text(result.model_dump_json(indent=2), encoding="utf-8")
        except OSError as exc:  # pragma: no cover - hard to trigger deterministically
            log.error(
                "storage.unavailable",
                idempotency_key=request.idempotency_key,
                error=str(exc),
            )
            return PersistResult.fail(error_code=StorageErrorCode.UNAVAILABLE, error=str(exc))

        log.info(
            "storage.persisted",
            idempotency_key=request.idempotency_key,
            storage_asset_id=storage_asset_id,
            storage_uri=storage_uri,
            tier=AssetTier.BRONZE.value,
        )
        return result

    @staticmethod
    def _atomic_copy(source: pathlib.Path, destination: pathlib.Path) -> None:
        """Copy *source* to *destination* via a temporary file and a rename."""
        tmp = destination.parent / f".{destination.name}.tmp-{uuid4().hex}"
        shutil.copyfile(source, tmp)
        os.replace(tmp, destination)


__all__ = ["LocalStorageAdapter"]
