"""Tests for the core model vocabulary (identity, metadata, states, contracts)."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

import pytest
from lattinus_ingestion.core.errors import InvalidStateTransitionError
from lattinus_ingestion.core.identity import (
    IDENTITY_REVISION,
    generate_asset_id,
    generate_idempotency_key,
)
from lattinus_ingestion.core.models import (
    AcquisitionMetadata,
    AssetBronzePersistedEvent,
    AssetIdentity,
    AssetState,
    AssetTier,
    CheckSeverity,
    CheckStatus,
    ContentFormat,
    LineageEdge,
    PersistRequest,
    PersistResult,
    Provider,
    QualityCheckResult,
    QualityGate,
    SpatialRef,
    StorageErrorCode,
    ValidationReport,
)
from lattinus_ingestion.core.states import (
    assert_can_transition,
    can_transition,
    get_valid_next_states,
)
from pydantic import ValidationError

FIXED_DT = datetime(2024, 1, 1, 12, 0, 0, tzinfo=UTC)
CHECKSUM = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
AREA = "-44.000000,-11.000000,-43.000000,-10.000000"


# --------------------------------------------------------------------------- #
# Identity
# --------------------------------------------------------------------------- #
def test_generate_asset_id_deterministic():
    a = generate_asset_id("sentinel2", "S2B_TEST", "MSIL2A", FIXED_DT, AREA)
    b = generate_asset_id("sentinel2", "S2B_TEST", "MSIL2A", FIXED_DT, AREA)
    assert a == b
    assert isinstance(a, UUID)


def test_generate_asset_id_none_and_empty_provider_asset_id_match():
    a = generate_asset_id("planet", None, "PSScene", FIXED_DT, AREA)
    b = generate_asset_id("planet", "", "PSScene", FIXED_DT, AREA)
    assert a == b


def test_generate_asset_id_revision_changes_id():
    a = generate_asset_id("sentinel2", "X", "MSIL2A", FIXED_DT, AREA, revision=1)
    b = generate_asset_id("sentinel2", "X", "MSIL2A", FIXED_DT, AREA, revision=2)
    assert a != b
    assert IDENTITY_REVISION == 1


def test_generate_asset_id_rejects_naive_and_empty_provider():
    with pytest.raises(ValueError, match="timezone-aware"):
        generate_asset_id("p", "x", "P", datetime(2024, 1, 1, 12, 0, 0), AREA)
    with pytest.raises(ValueError, match="non-empty"):
        generate_asset_id("", "x", "P", FIXED_DT, AREA)


def test_generate_idempotency_key_is_sha256():
    key = generate_idempotency_key("sentinel2", "S2B_TEST", 1, "MSIL2A", "area1")
    assert key == generate_idempotency_key("sentinel2", "S2B_TEST", 1, "MSIL2A", "area1")
    assert len(key) == 64
    assert key != generate_idempotency_key("sentinel2", "S2B_TEST", 2, "MSIL2A", "area1")


# --------------------------------------------------------------------------- #
# AssetIdentity (frozen value object)
# --------------------------------------------------------------------------- #
def test_asset_identity_valid_and_frozen():
    identity = AssetIdentity(asset_id=uuid4(), idempotency_key=CHECKSUM, provider_asset_id="S2B")
    assert identity.provider_asset_id == "S2B"
    with pytest.raises(ValidationError):
        identity.provider_asset_id = "nope"  # type: ignore[misc]


def test_asset_identity_rejects_non_sha256_key():
    with pytest.raises(ValidationError, match="SHA-256"):
        AssetIdentity(asset_id=uuid4(), idempotency_key="abc")


# --------------------------------------------------------------------------- #
# AcquisitionMetadata
# --------------------------------------------------------------------------- #
def _minimal_metadata(**overrides) -> AcquisitionMetadata:
    base = {
        "asset_id": uuid4(),
        "idempotency_key": CHECKSUM,
        "provider": Provider.SENTINEL2_MSI,
        "provider_asset_id": "S2B_TEST",
        "product": "MSIL2A",
        "acquired_at": FIXED_DT,
        "ingested_at": FIXED_DT,
        "storage_checksum": CHECKSUM,
        "source_uri": "https://example.com/test.SAFE",
        "run_id": "run-1",
        "correlation_id": "corr-1",
    }
    base.update(overrides)
    return AcquisitionMetadata(**base)


def test_acquisition_metadata_minimal_defaults():
    md = _minimal_metadata()
    assert md.state is AssetState.DISCOVERED
    assert md.spatial_ref is None
    assert md.size_bytes is None
    assert md.lineage_refs == []


def test_acquisition_metadata_missing_required_raises():
    with pytest.raises(ValidationError):
        AcquisitionMetadata(asset_id=uuid4())


def test_acquisition_metadata_provider_is_closed_set():
    with pytest.raises(ValidationError):
        _minimal_metadata(provider="unknown-provider")


def test_acquisition_metadata_forbids_extra_fields():
    with pytest.raises(ValidationError):
        _minimal_metadata(unexpected="x")


def test_acquisition_metadata_cloud_cover_range():
    md = _minimal_metadata(cloud_cover_pct=12.5)
    assert md.cloud_cover_pct == 12.5
    with pytest.raises(ValidationError):
        _minimal_metadata(cloud_cover_pct=150.0)


def test_acquisition_metadata_requires_aware_datetimes():
    with pytest.raises(ValidationError, match="timezone-aware"):
        _minimal_metadata(acquired_at=datetime(2024, 1, 1, 12, 0, 0))


def test_acquisition_metadata_optional_blocks():
    md = _minimal_metadata(
        spatial_ref=SpatialRef(epsg=32724, bbox=(500000.0, 8700000.0, 600000.0, 8800000.0)),
        format=ContentFormat.COG,
        tags={"resolution": "10m"},
    )
    assert md.spatial_ref is not None
    assert md.spatial_ref.epsg == 32724
    assert md.format is ContentFormat.COG


# --------------------------------------------------------------------------- #
# SpatialRef
# --------------------------------------------------------------------------- #
def test_spatial_ref_defaults_and_values():
    assert SpatialRef().epsg is None
    sr = SpatialRef(epsg=32724, geometry_type="Polygon")
    assert sr.epsg == 32724 and sr.geometry_type == "Polygon"


# --------------------------------------------------------------------------- #
# State machine
# --------------------------------------------------------------------------- #
def test_valid_transitions():
    assert can_transition(AssetState.DISCOVERED, AssetState.STAGED)
    assert can_transition(AssetState.VALIDATED, AssetState.PERSISTED)
    assert not can_transition(AssetState.DISCOVERED, AssetState.PUBLISHED)


def test_terminal_states_have_no_exit():
    for terminal in (AssetState.PUBLISHED, AssetState.QUARANTINED, AssetState.FAILED):
        assert get_valid_next_states(terminal) == set()


def test_assert_can_transition_raises():
    assert_can_transition(AssetState.STAGED, AssetState.VALIDATED)
    with pytest.raises(InvalidStateTransitionError):
        assert_can_transition(AssetState.PUBLISHED, AssetState.STAGED)


# --------------------------------------------------------------------------- #
# Quality report
# --------------------------------------------------------------------------- #
def _report(*checks: QualityCheckResult) -> ValidationReport:
    return ValidationReport(asset_id=uuid4(), generated_at=FIXED_DT, checks=list(checks))


def test_report_passes_without_blocking_failure():
    report = _report(
        QualityCheckResult(
            gate=QualityGate.CHECKSUM, severity=CheckSeverity.BLOCK, status=CheckStatus.PASS
        ),
        QualityCheckResult(
            gate=QualityGate.CLOUD_COVER, severity=CheckSeverity.WARN, status=CheckStatus.WARN
        ),
    )
    assert report.passed
    assert report.blocking_failures == []


def test_report_blocking_failure_and_retryability():
    retryable = _report(
        QualityCheckResult(
            gate=QualityGate.CHECKSUM,
            severity=CheckSeverity.BLOCK,
            status=CheckStatus.FAIL,
            retryable=True,
        )
    )
    assert not retryable.passed and retryable.retryable

    definitive = _report(
        QualityCheckResult(
            gate=QualityGate.FORMAT,
            severity=CheckSeverity.BLOCK,
            status=CheckStatus.FAIL,
            retryable=False,
        )
    )
    assert not definitive.passed and not definitive.retryable


# --------------------------------------------------------------------------- #
# Storage boundary (IF-001)
# --------------------------------------------------------------------------- #
def test_persist_request_and_success_result():
    request = PersistRequest(
        asset_id=uuid4(),
        provider_asset_id="S2B_TEST",
        idempotency_key=CHECKSUM,
        provider=Provider.SENTINEL2_MSI,
        acquired_at=FIXED_DT,
        content_ref="/staging/test.tif",
        content_type="image/tiff",
        format=ContentFormat.COG,
        size_bytes=1024,
        checksum=CHECKSUM,
        metadata=_minimal_metadata(),
        correlation_id="corr-1",
    )
    assert request.format is ContentFormat.COG

    result = PersistResult.ok(
        storage_asset_id="stor-1",
        storage_uri="bronze://sentinel2/2024/test.tif",
        written_at=FIXED_DT,
        event_id="evt-1",
    )
    assert result.success and result.tier is AssetTier.BRONZE
    assert not result.retryable


def test_persist_failure_retryability():
    assert PersistResult.fail(error_code=StorageErrorCode.TIMEOUT).retryable
    assert not PersistResult.fail(error_code=StorageErrorCode.QUALITY_REJECTED).retryable


# --------------------------------------------------------------------------- #
# Event (EVT-001)
# --------------------------------------------------------------------------- #
def test_bronze_persisted_event():
    event = AssetBronzePersistedEvent(
        event_id="evt-1",
        occurred_at=FIXED_DT,
        asset_id=uuid4(),
        idempotency_key=CHECKSUM,
        storage_asset_id="stor-1",
        storage_uri="bronze://sentinel2/2024/test.tif",
        provider=Provider.SENTINEL2_MSI,
        correlation_id="corr-1",
    )
    assert event.event_type == "asset.bronze.persisted"
    assert event.tier is AssetTier.BRONZE


def test_event_rejects_non_bronze_tier():
    with pytest.raises(ValidationError, match="tier=bronze"):
        AssetBronzePersistedEvent(
            event_id="evt-1",
            occurred_at=FIXED_DT,
            asset_id=uuid4(),
            idempotency_key=CHECKSUM,
            storage_asset_id="stor-1",
            storage_uri="staging://x",
            tier=AssetTier.STAGING,
            provider=Provider.LANDSAT89_MSI,
            correlation_id="corr-1",
        )


# --------------------------------------------------------------------------- #
# Lineage
# --------------------------------------------------------------------------- #
def test_lineage_edge():
    edge = LineageEdge(
        target_asset_id=uuid4(),
        from_state=AssetState.STAGED,
        to_state=AssetState.VALIDATED,
        run_id="run-1",
        trigger="quality_gate",
        occurred_at=FIXED_DT,
    )
    assert edge.source_asset_id is None
