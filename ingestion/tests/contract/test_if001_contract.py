"""Contract tests for the Storage boundary (IF-001).

Guard the field surface of ``persist_bronze`` input/output and the error codes
against IF-001. A breaking change here must bump the contract major (IF-001 §7).
"""

from __future__ import annotations

from lattinus_ingestion.core.models import PersistRequest, PersistResult, StorageErrorCode

# IF-001 §Operação: persist_bronze(asset) — input fields. "content" is modeled as
# the streaming-friendly `content_ref`; "quality_report" is optional on the wire.
IF001_INPUT_FIELDS = {
    "asset_id",
    "provider_asset_id",
    "idempotency_key",
    "provider",
    "acquired_at",
    "content_ref",  # IF-001: content (staging path or stream)
    "content_type",
    "format",
    "size_bytes",
    "checksum",
    "metadata",
    "quality_report",
    "correlation_id",
}

IF001_OUTPUT_FIELDS = {
    "storage_asset_id",
    "storage_uri",
    "tier",
    "written_at",
    "deduplicated",
    "event_id",
    "success",
    "error_code",
    "error",
}

IF001_ERROR_CODES = {
    "INVALID_REQUEST",
    "QUALITY_REJECTED",
    "UNAUTHORIZED",
    "RATE_LIMITED",
    "TIMEOUT",
    "UNAVAILABLE",
    "CONFLICT",
}


def test_persist_request_covers_if001_input():
    assert IF001_INPUT_FIELDS <= set(PersistRequest.model_fields)


def test_persist_result_covers_if001_output():
    assert IF001_OUTPUT_FIELDS <= set(PersistResult.model_fields)


def test_storage_error_codes_match_if001():
    assert {code.value for code in StorageErrorCode} == IF001_ERROR_CODES
