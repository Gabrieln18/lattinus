"""Tests for the format-aware content inspectors (required-variables gate)."""

from __future__ import annotations

import pathlib

from lattinus_ingestion.catalog import (
    QualityGateValidator,
    RasterBandInspector,
    Sentinel2BandInspector,
)
from lattinus_ingestion.catalog.quality.inspectors import read_tiff_band_count
from lattinus_ingestion.core.models.enums import CheckStatus, ContentFormat, QualityGate
from lattinus_ingestion.core.models.quality import ValidationReport


def _required(report: ValidationReport):
    return next(check for check in report.checks if check.gate is QualityGate.REQUIRED_VARIABLES)


def test_band_count_is_read_from_the_tiff_header(make_artifact, build_tiff) -> None:
    artifact = make_artifact(payload=build_tiff(13))

    assert read_tiff_band_count(pathlib.Path(artifact.staging_path)) == 13


def test_sentinel2_inspector_passes_the_expected_band_set(make_artifact, build_tiff) -> None:
    validator = QualityGateValidator(content_inspector=Sentinel2BandInspector())

    report = validator.validate(make_artifact(payload=build_tiff(13)))

    assert _required(report).status is CheckStatus.PASS
    assert report.passed is True


def test_sentinel2_inspector_blocks_a_wrong_band_count(make_artifact, build_tiff) -> None:
    validator = QualityGateValidator(content_inspector=Sentinel2BandInspector())

    report = validator.validate(make_artifact(payload=build_tiff(4)))

    check = _required(report)
    assert check.status is CheckStatus.FAIL
    assert check.retryable is False
    assert report.passed is False


def test_inspector_skips_content_it_cannot_probe(make_artifact) -> None:
    validator = QualityGateValidator(content_inspector=Sentinel2BandInspector())
    hdf5 = b"\x89HDF\r\n\x1a\n" + b"\x00" * 8

    report = validator.validate(make_artifact(payload=hdf5, format=ContentFormat.HDF5))

    assert _required(report).status is CheckStatus.SKIPPED
    assert report.passed is True


def test_minimum_bands_variant(make_artifact, build_tiff) -> None:
    validator = QualityGateValidator(content_inspector=RasterBandInspector(minimum_bands=10))

    passed = validator.validate(make_artifact(payload=build_tiff(12)))
    failed = validator.validate(make_artifact(payload=build_tiff(3), filename="p2"))

    assert _required(passed).status is CheckStatus.PASS
    assert _required(failed).status is CheckStatus.FAIL
