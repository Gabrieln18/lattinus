"""Unit tests for the quality-gate checks over a staged artifact."""

from __future__ import annotations

import pathlib

from lattinus_ingestion.catalog import QualityGateValidator
from lattinus_ingestion.catalog.quality.checks import detect_content_format
from lattinus_ingestion.core.config import Settings
from lattinus_ingestion.core.models.enums import (
    CheckSeverity,
    CheckStatus,
    ContentFormat,
    QualityGate,
)
from lattinus_ingestion.core.models.quality import QualityCheckResult, ValidationReport


def _gate(report: ValidationReport, gate: QualityGate) -> QualityCheckResult:
    return next(check for check in report.checks if check.gate is gate)


def _fails(report: ValidationReport, gate: QualityGate) -> QualityCheckResult:
    check = _gate(report, gate)
    assert check.status is CheckStatus.FAIL, check.message
    assert check.severity is CheckSeverity.BLOCK
    return check


def test_valid_artifact_passes(make_artifact) -> None:
    report = QualityGateValidator().validate(make_artifact())

    assert report.passed is True
    assert report.retryable is False
    assert len(report.checks) == 6
    statuses = {check.status for check in report.checks}
    assert statuses <= {CheckStatus.PASS, CheckStatus.SKIPPED}


def test_checksum_mismatch_is_a_retryable_block(make_artifact) -> None:
    report = QualityGateValidator().validate(make_artifact(checksum="0" * 64))

    check = _fails(report, QualityGate.CHECKSUM)
    assert check.retryable is True
    assert report.passed is False
    assert report.retryable is True


def test_missing_staged_file_is_a_retryable_block(make_artifact) -> None:
    artifact = make_artifact()
    pathlib.Path(artifact.staging_path).unlink()

    report = QualityGateValidator().validate(artifact)

    assert _fails(report, QualityGate.CHECKSUM).retryable is True
    assert _gate(report, QualityGate.SIZE_LIMITS).status is CheckStatus.SKIPPED
    assert report.retryable is True


def test_missing_declared_format_blocks(make_artifact) -> None:
    report = QualityGateValidator().validate(make_artifact(format=None))

    assert _fails(report, QualityGate.FORMAT).retryable is False
    assert report.retryable is False


def test_declared_format_disagreeing_with_content_blocks(make_artifact) -> None:
    # The bytes carry a TIFF header while the metadata declares NetCDF.
    report = QualityGateValidator().validate(make_artifact(format=ContentFormat.NETCDF))

    check = _fails(report, QualityGate.FORMAT)
    assert "disagrees" in check.message


def test_format_outside_the_accepted_set_blocks(make_artifact) -> None:
    settings = Settings(accepted_formats=["netcdf"])

    report = QualityGateValidator(settings=settings).validate(make_artifact())

    assert _fails(report, QualityGate.FORMAT).retryable is False


def test_undetectable_content_format_is_skipped_not_blocked(make_artifact) -> None:
    report = QualityGateValidator().validate(make_artifact(payload=b"\x00" * 16))

    check = _gate(report, QualityGate.FORMAT)
    assert check.status is CheckStatus.SKIPPED
    assert report.passed is True


def test_required_variables_are_skipped_without_an_inspector(make_artifact) -> None:
    check = _gate(QualityGateValidator().validate(make_artifact()), QualityGate.REQUIRED_VARIABLES)

    assert check.status is CheckStatus.SKIPPED
    assert check.severity is CheckSeverity.WARN


def test_required_variables_use_the_injected_inspector(make_artifact) -> None:
    class _Inspector:
        def inspect(self, artifact) -> QualityCheckResult:  # noqa: ANN001
            return QualityCheckResult(
                gate=QualityGate.REQUIRED_VARIABLES,
                severity=CheckSeverity.BLOCK,
                status=CheckStatus.FAIL,
                message="required band B08 is absent",
            )

    report = QualityGateValidator(content_inspector=_Inspector()).validate(make_artifact())

    assert _fails(report, QualityGate.REQUIRED_VARIABLES).message == "required band B08 is absent"
    assert report.passed is False


def test_empty_required_metadata_blocks(make_artifact) -> None:
    report = QualityGateValidator().validate(make_artifact(product=""))

    assert _fails(report, QualityGate.MINIMAL_METADATA).retryable is False


def test_spatial_format_without_spatial_ref_blocks(make_artifact) -> None:
    report = QualityGateValidator().validate(make_artifact(spatial_ref=None))

    check = _fails(report, QualityGate.MINIMAL_METADATA)
    assert "spatial" in check.message


def test_cloud_cover_above_the_ceiling_blocks(make_artifact) -> None:
    settings = Settings(max_cloud_cover_pct=1.0)

    report = QualityGateValidator(settings=settings).validate(make_artifact())

    assert _fails(report, QualityGate.CLOUD_COVER).retryable is False


def test_absent_cloud_cover_is_skipped(make_artifact) -> None:
    report = QualityGateValidator().validate(make_artifact(cloud_cover_pct=None))

    assert _gate(report, QualityGate.CLOUD_COVER).status is CheckStatus.SKIPPED
    assert report.passed is True


def test_size_below_the_minimum_blocks(make_artifact) -> None:
    settings = Settings(min_asset_size_bytes=1000)

    report = QualityGateValidator(settings=settings).validate(make_artifact())

    assert _fails(report, QualityGate.SIZE_LIMITS).retryable is False


def test_size_above_the_safety_ceiling_blocks(make_artifact) -> None:
    settings = Settings(max_asset_size_bytes=8)

    report = QualityGateValidator(settings=settings).validate(make_artifact())

    assert _fails(report, QualityGate.SIZE_LIMITS).retryable is False


def test_declared_size_disagreeing_with_product_blocks(make_artifact) -> None:
    report = QualityGateValidator().validate(make_artifact(size_bytes=999))

    check = _fails(report, QualityGate.SIZE_LIMITS)
    assert "disagrees" in check.message


def test_detect_content_format_reads_the_header(tmp_path: pathlib.Path) -> None:
    tiff = tmp_path / "a.tif"
    tiff.write_bytes(b"II*\x00" + b"\x00" * 8)
    hdf5 = tmp_path / "b.h5"
    hdf5.write_bytes(b"\x89HDF\r\n\x1a\n" + b"\x00" * 8)
    netcdf = tmp_path / "c.nc"
    netcdf.write_bytes(b"CDF\x02" + b"\x00" * 8)

    assert detect_content_format(tiff) is ContentFormat.GEOTIFF
    assert detect_content_format(hdf5) is ContentFormat.HDF5
    assert detect_content_format(netcdf) is ContentFormat.NETCDF
    assert detect_content_format(tmp_path / "missing") is None
