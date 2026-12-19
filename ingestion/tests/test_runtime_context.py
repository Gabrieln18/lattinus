"""Tests for the per-run acquisition context."""

from __future__ import annotations

import pathlib
from datetime import UTC, datetime

from lattinus_ingestion.runtime import RunContext


def test_create_mints_distinct_identifiers() -> None:
    first = RunContext.create("/tmp/run-a")
    second = RunContext.create("/tmp/run-b")
    assert first.run_id
    assert first.correlation_id
    assert first.run_id != second.run_id
    assert first.correlation_id != second.correlation_id


def test_create_defaults_start_time_to_utc_now() -> None:
    context = RunContext.create("/tmp/run")
    assert context.started_at.tzinfo is not None


def test_create_reuses_supplied_identifiers_and_root() -> None:
    moment = datetime(2026, 1, 1, tzinfo=UTC)
    context = RunContext.create(
        "/tmp/run",
        run_id="run-1",
        correlation_id="corr-1",
        started_at=moment,
    )
    assert context.run_id == "run-1"
    assert context.correlation_id == "corr-1"
    assert context.started_at == moment
    assert context.staging_root == pathlib.Path("/tmp/run")
