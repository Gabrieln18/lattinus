"""Pure quality checks over a staged artifact.

Each check inspects one aspect of a :class:`StagedArtifact` and returns a single
immutable :class:`QualityCheckResult`. The checks are pure functions of their
inputs — the staged bytes on disk and the acquisition metadata — with no
provider knowledge and no hidden state, so each gate is exercised in isolation.

Failure semantics follow the boundary rule: a ``block`` failure stops the asset.
A retryable failure means a repeat of the acquisition may resolve it (missing or
corrupt bytes → re-acquire); a definitive failure means the input itself is
wrong (bad format, missing metadata, out-of-range size or cloud cover).
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Catalog Quality
#
# File:         checks.py
# Description:  Defines the pure quality-gate checks over a staged artifact.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

import pathlib
from typing import Protocol, runtime_checkable

from lattinus_ingestion.core.hashing import sha256_file
from lattinus_ingestion.core.models.artifact import StagedArtifact
from lattinus_ingestion.core.models.enums import (
    CheckSeverity,
    CheckStatus,
    ContentFormat,
    QualityGate,
)
from lattinus_ingestion.core.models.quality import QualityCheckResult

# Content families: a declared format is compatible with a detected family when
# both map to the same name. Formats that cannot be told apart from a header
# (e.g. a COG is a tiled TIFF) share the family of their container.
_FORMAT_FAMILY: dict[ContentFormat, str | None] = {
    ContentFormat.GEOTIFF: "tiff",
    ContentFormat.COG: "tiff",
    ContentFormat.HDF5: "hdf5",
    ContentFormat.NETCDF: "netcdf",
    ContentFormat.SLC: None,
}

# Formats that carry geospatial data and therefore require a spatial reference.
_SPATIAL_FORMATS = frozenset({ContentFormat.GEOTIFF, ContentFormat.COG, ContentFormat.SLC})

_TIFF_MAGIC = (b"II*\x00", b"MM\x00*")
_HDF5_MAGIC = b"\x89HDF\r\n\x1a\n"
_NETCDF_MAGIC = b"CDF"


def _result(
    gate: QualityGate,
    severity: CheckSeverity,
    status: CheckStatus,
    message: str,
    *,
    retryable: bool = False,
) -> QualityCheckResult:
    return QualityCheckResult(
        gate=gate,
        severity=severity,
        status=status,
        message=message,
        retryable=retryable,
    )


def _block(gate: QualityGate, message: str, *, retryable: bool = False) -> QualityCheckResult:
    return _result(gate, CheckSeverity.BLOCK, CheckStatus.FAIL, message, retryable=retryable)


def _pass(gate: QualityGate, message: str = "ok") -> QualityCheckResult:
    return _result(gate, CheckSeverity.BLOCK, CheckStatus.PASS, message)


def _skipped(gate: QualityGate, message: str) -> QualityCheckResult:
    return _result(gate, CheckSeverity.WARN, CheckStatus.SKIPPED, message)


@runtime_checkable
class ContentInspector(Protocol):
    """Format- or provider-specific probe for content-level gates.

    Required bands/variables cannot be read without knowing the asset's internal
    layout, so that gate is delegated to a strategy supplied with the connector
    or the format. It returns the ``REQUIRED_VARIABLES`` check result.
    """

    def inspect(self, artifact: StagedArtifact) -> QualityCheckResult:
        """Return the required-variables check for *artifact*."""
        ...


def detect_content_format(path: pathlib.Path) -> ContentFormat | None:
    """Best-effort detect the container format from the file header.

    Returns ``None`` when the header matches no known family (the gate then
    treats the declared format as unverified rather than failing it).
    """
    try:
        with path.open("rb") as handle:
            head = handle.read(8)
    except OSError:
        return None
    if head[:4] in _TIFF_MAGIC:
        return ContentFormat.GEOTIFF
    if head.startswith(_HDF5_MAGIC):
        return ContentFormat.HDF5
    if head[:3] == _NETCDF_MAGIC:
        return ContentFormat.NETCDF
    return None


def _detected_family(path: pathlib.Path) -> str | None:
    detected = detect_content_format(path)
    return _FORMAT_FAMILY.get(detected) if detected is not None else None


def check_checksum(artifact: StagedArtifact) -> QualityCheckResult:
    """Integrity: the staged bytes must exist and match the recorded checksum."""
    path = pathlib.Path(artifact.staging_path)
    if not path.is_file():
        return _block(
            QualityGate.CHECKSUM,
            "staged content is missing; re-acquire the asset",
            retryable=True,
        )
    actual = sha256_file(path)
    if actual != artifact.checksum:
        return _block(
            QualityGate.CHECKSUM,
            "checksum mismatch: staged content does not match the recorded digest",
            retryable=True,
        )
    return _pass(QualityGate.CHECKSUM)


def check_format(
    artifact: StagedArtifact,
    *,
    accepted_formats: tuple[str, ...] = (),
) -> QualityCheckResult:
    """Format and content type: declared, accepted and consistent with the bytes."""
    declared = artifact.metadata.format
    if declared is None:
        return _block(QualityGate.FORMAT, "declared content format is missing")
    if accepted_formats and declared.value not in accepted_formats:
        return _block(
            QualityGate.FORMAT,
            f"format '{declared.value}' is not in the accepted set {sorted(accepted_formats)}",
        )
    detected = _detected_family(pathlib.Path(artifact.staging_path))
    if detected is None:
        return _skipped(
            QualityGate.FORMAT,
            "content format not detectable from the header; "
            f"declared '{declared.value}' left unverified",
        )
    declared_family = _FORMAT_FAMILY.get(declared)
    if declared_family is not None and detected != declared_family:
        return _block(
            QualityGate.FORMAT,
            f"declared format '{declared.value}' disagrees with detected content '{detected}'",
        )
    return _pass(QualityGate.FORMAT)


def check_minimal_metadata(artifact: StagedArtifact) -> QualityCheckResult:
    """Minimal metadata and the metadata↔product consistency it implies."""
    metadata = artifact.metadata
    missing = [
        name
        for name, value in (
            ("product", metadata.product),
            ("source_uri", metadata.source_uri),
            ("run_id", metadata.run_id),
            ("correlation_id", metadata.correlation_id),
        )
        if not value
    ]
    if missing:
        return _block(
            QualityGate.MINIMAL_METADATA,
            f"required metadata is missing or empty: {', '.join(missing)}",
        )
    if metadata.format in _SPATIAL_FORMATS and metadata.spatial_ref is None:
        return _block(
            QualityGate.MINIMAL_METADATA,
            f"format '{metadata.format.value}' is spatial but the spatial reference is missing",
        )
    return _pass(QualityGate.MINIMAL_METADATA)


def check_cloud_cover(
    artifact: StagedArtifact,
    *,
    max_cloud_cover_pct: float | None = None,
) -> QualityCheckResult:
    """Cloud cover: reported value must stay within the configured ceiling."""
    pct = artifact.metadata.cloud_cover_pct
    if pct is None:
        return _skipped(QualityGate.CLOUD_COVER, "cloud cover not reported; gate not applicable")
    if max_cloud_cover_pct is not None and pct > max_cloud_cover_pct:
        return _block(
            QualityGate.CLOUD_COVER,
            f"cloud cover {pct}% exceeds the ceiling {max_cloud_cover_pct}%",
        )
    return _pass(QualityGate.CLOUD_COVER)


def check_size_limits(
    artifact: StagedArtifact,
    *,
    min_bytes: int = 1,
    max_bytes: int | None = None,
) -> QualityCheckResult:
    """Size limits (safety) and the declared-vs-actual product size consistency."""
    path = pathlib.Path(artifact.staging_path)
    if not path.is_file():
        return _skipped(QualityGate.SIZE_LIMITS, "staged content missing; size gate not applicable")
    actual = path.stat().st_size
    if actual < min_bytes:
        return _block(
            QualityGate.SIZE_LIMITS, f"asset size {actual}B is below the minimum {min_bytes}B"
        )
    if max_bytes is not None and actual > max_bytes:
        return _block(
            QualityGate.SIZE_LIMITS,
            f"asset size {actual}B exceeds the safety ceiling {max_bytes}B",
        )
    declared = artifact.metadata.size_bytes
    if declared is not None and declared != actual:
        return _block(
            QualityGate.SIZE_LIMITS,
            f"declared size {declared}B disagrees with the staged product size {actual}B",
        )
    return _pass(QualityGate.SIZE_LIMITS)


__all__ = [
    "ContentInspector",
    "check_checksum",
    "check_cloud_cover",
    "check_format",
    "check_minimal_metadata",
    "check_size_limits",
    "detect_content_format",
]
