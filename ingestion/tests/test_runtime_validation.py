"""Tests for the quality-gate step inside the acquisition cycle."""

from __future__ import annotations

import asyncio
import json
import pathlib

from lattinus_ingestion.catalog import QualityGateValidator, QuarantineStore
from lattinus_ingestion.core.config import Settings
from lattinus_ingestion.core.models.enums import AssetState


def test_acquire_validates_when_a_validator_is_injected(make_connector, make_runtime) -> None:
    connector = make_connector()
    runtime = make_runtime(validator=QualityGateValidator())

    results = asyncio.run(runtime.acquire(connector))

    assert results[0].metadata.state is AssetState.VALIDATED


def test_acquire_without_a_validator_leaves_the_asset_staged(make_connector, make_runtime) -> None:
    connector = make_connector()
    runtime = make_runtime()

    results = asyncio.run(runtime.acquire(connector))

    assert results[0].metadata.state is AssetState.STAGED


def test_retryable_failure_moves_the_asset_to_retrying(make_connector, make_runtime) -> None:
    connector = make_connector()
    runtime = make_runtime(validator=QualityGateValidator())

    items = asyncio.run(runtime.discover(connector))
    asset = asyncio.run(runtime.stage(connector, items[0]))
    asset.staging_path.unlink()

    report = runtime.validate(asset)

    assert report.passed is False
    assert report.retryable is True
    assert asset.metadata.state is AssetState.RETRYING


def test_definitive_failure_is_quarantined_and_retained(
    make_connector, make_runtime, tmp_path: pathlib.Path
) -> None:
    connector = make_connector()
    store = QuarantineStore.at(tmp_path / "quarantine")
    runtime = make_runtime(
        validator=QualityGateValidator(settings=Settings(max_cloud_cover_pct=1.0)),
        quarantine=store,
    )

    results = asyncio.run(runtime.acquire(connector))
    asset = results[0]

    assert asset.metadata.state is AssetState.QUARANTINED
    record_dir = store.root / str(asset.metadata.asset_id)
    report_file = record_dir / "report.json"
    assert report_file.is_file()
    assert (record_dir / "payload").is_file()

    audit = json.loads(report_file.read_text(encoding="utf-8"))
    assert "cloud cover" in audit["reason"]
    assert audit["checksum"] == asset.checksum
    gate_checks = audit["report"]["checks"]
    assert any(
        check["gate"] == "cloud_cover" and check["status"] == "fail" for check in gate_checks
    )
