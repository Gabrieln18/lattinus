"""Per-run acquisition context: the run and correlation identifiers.

Every acquisition belongs to one run. The run context mints the identifiers that
travel with each asset — ``run_id`` for the executing run, ``correlation_id`` for
end-to-end tracing — and anchors the run's staging root.

The values here are opaque and random, minted once per run. Identity that must be
reproducible (asset id, idempotency key) is derived deterministically elsewhere,
never here.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Runtime
#
# File:         context.py
# Description:  Defines the per-run acquisition context and its identifiers.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

import dataclasses
import pathlib
import uuid
from datetime import UTC, datetime


def new_run_id() -> str:
    """Return a fresh, opaque identifier for a run."""
    return uuid.uuid4().hex


def new_correlation_id() -> str:
    """Return a fresh, opaque end-to-end tracing identifier."""
    return uuid.uuid4().hex


@dataclasses.dataclass(frozen=True)
class RunContext:
    """Immutable context shared by every asset of one acquisition run."""

    run_id: str
    correlation_id: str
    staging_root: pathlib.Path
    started_at: datetime

    @classmethod
    def create(
        cls,
        staging_root: str | pathlib.Path,
        *,
        run_id: str | None = None,
        correlation_id: str | None = None,
        started_at: datetime | None = None,
    ) -> RunContext:
        """Build a context, minting the identifiers when they are not supplied.

        Supplying ``run_id``/``correlation_id`` lets a retried run reuse the same
        identifiers, so downstream records stay attached to one logical run.
        """
        moment = started_at if started_at is not None else datetime.now(UTC)
        return cls(
            run_id=run_id if run_id is not None else new_run_id(),
            correlation_id=(correlation_id if correlation_id is not None else new_correlation_id()),
            staging_root=pathlib.Path(staging_root),
            started_at=moment,
        )


__all__ = ["RunContext", "new_correlation_id", "new_run_id"]
