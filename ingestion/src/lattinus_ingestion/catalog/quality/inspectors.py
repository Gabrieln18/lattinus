"""Format-aware content inspectors for the required-variables gate.

The required-bands/variables gate cannot be judged from metadata alone: it needs
the asset's internal layout. An inspector implements the ``ContentInspector``
seam and reads the staged content.

``RasterBandInspector`` reads the band count from a (Geo)TIFF/COG header without
any raster dependency (it parses the TIFF IFD directly). ``Sentinel2BandInspector``
presets that expectation to the Sentinel-2 L2A band set. Formats the reader
cannot probe (HDF5, NetCDF, SLC) report the gate as ``SKIPPED`` (a warn, never a
fake pass).
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Catalog Quality
#
# File:         inspectors.py
# Description:  Defines the format-aware content inspectors of the gate.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

import dataclasses
import pathlib
import struct

from lattinus_ingestion.core.models.enums import CheckSeverity, CheckStatus, QualityGate
from lattinus_ingestion.core.models.quality import QualityCheckResult

# TIFF tag numbers used by the reader.
_SAMPLES_PER_PIXEL = 277
_TIFF_FIELD_SHORT = 3
_BYTE_ORDERS = {b"II": "<", b"MM": ">"}

# Sentinel-2 L2A delivers 13 reflectance/classification bands (B01–B12 + SCL).
SENTINEL2_L2A_BANDS = 13


def read_tiff_band_count(path: pathlib.Path) -> int | None:
    """Return the band count (``SamplesPerPixel``) of a (Geo)TIFF, or ``None``.

    Parses the file header and the first IFD directly — no raster dependency.
    Returns ``None`` for anything that is not a readable TIFF (including COG,
    whose container is a TIFF).
    """
    try:
        handle = path.open("rb")
    except OSError:
        return None
    with handle:
        header = handle.read(8)
        if len(header) < 8:
            return None
        order = _BYTE_ORDERS.get(header[:2])
        if order is None or struct.unpack(f"{order}H", header[2:4])[0] != 42:
            return None
        ifd_offset = struct.unpack(f"{order}I", header[4:8])[0]
        if ifd_offset == 0:
            return None
        handle.seek(ifd_offset)
        raw_count = handle.read(2)
        if len(raw_count) < 2:
            return None
        for _ in range(struct.unpack(f"{order}H", raw_count)[0]):
            entry = handle.read(12)
            if len(entry) < 12:
                return None
            tag, field_type, count, value = struct.unpack(f"{order}HHII", entry)
            if tag == _SAMPLES_PER_PIXEL and field_type == _TIFF_FIELD_SHORT and count == 1:
                return struct.unpack(f"{order}H", entry[8:10])[0]
        return None


def _bands_result(
    bands: int | None, *, expected: int | None, minimum: int | None
) -> QualityCheckResult:
    if bands is None:
        return QualityCheckResult(
            gate=QualityGate.REQUIRED_VARIABLES,
            severity=CheckSeverity.WARN,
            status=CheckStatus.SKIPPED,
            message="band count not readable from the staged content",
        )
    if expected is not None and bands != expected:
        return QualityCheckResult(
            gate=QualityGate.REQUIRED_VARIABLES,
            severity=CheckSeverity.BLOCK,
            status=CheckStatus.FAIL,
            message=f"band count {bands} does not match the expected {expected}",
        )
    if minimum is not None and bands < minimum:
        return QualityCheckResult(
            gate=QualityGate.REQUIRED_VARIABLES,
            severity=CheckSeverity.BLOCK,
            status=CheckStatus.FAIL,
            message=f"band count {bands} is below the minimum {minimum}",
        )
    return QualityCheckResult(
        gate=QualityGate.REQUIRED_VARIABLES,
        severity=CheckSeverity.BLOCK,
        status=CheckStatus.PASS,
        message=f"band count {bands} ok",
    )


@dataclasses.dataclass(frozen=True)
class RasterBandInspector:
    """Content inspector that checks the band count of a (Geo)TIFF/COG asset."""

    expected_bands: int | None = None
    minimum_bands: int | None = None

    def inspect(self, artifact) -> QualityCheckResult:  # noqa: ANN001 - structural seam
        """Return the required-variables check for *artifact*."""
        path = pathlib.Path(artifact.staging_path)
        bands = read_tiff_band_count(path) if path.is_file() else None
        return _bands_result(bands, expected=self.expected_bands, minimum=self.minimum_bands)


@dataclasses.dataclass(frozen=True)
class Sentinel2BandInspector(RasterBandInspector):
    """Raster band probe preset to the Sentinel-2 L2A band count."""

    expected_bands: int | None = SENTINEL2_L2A_BANDS


__all__ = [
    "SENTINEL2_L2A_BANDS",
    "RasterBandInspector",
    "Sentinel2BandInspector",
    "read_tiff_band_count",
]
