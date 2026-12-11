"""Contract tests for the Bronze-persisted event (EVT-001).

Guard the payload of ``asset.bronze.persisted``. Consumers are idempotent by
``event_id`` and ``asset_id``; delivery is at-least-once (EVT-001 §Semântica).
"""

from __future__ import annotations

from lattinus_ingestion.core.models import (
    EVENT_TYPE,
    SCHEMA_VERSION,
    AssetBronzePersistedEvent,
)

EVT001_PAYLOAD_FIELDS = {
    "event_id",
    "event_type",
    "schema_version",
    "occurred_at",
    "producer",
    "asset_id",
    "provider_asset_id",
    "idempotency_key",
    "storage_asset_id",
    "storage_uri",
    "tier",
    "provider",
    "correlation_id",
}


def test_event_covers_evt001_payload():
    assert EVT001_PAYLOAD_FIELDS <= set(AssetBronzePersistedEvent.model_fields)


def test_event_constants_match_evt001():
    assert EVENT_TYPE == "asset.bronze.persisted"
    assert SCHEMA_VERSION == "1.0"


def test_event_defaults_match_evt001():
    fields = AssetBronzePersistedEvent.model_fields
    assert fields["event_type"].default == EVENT_TYPE
    assert fields["schema_version"].default == SCHEMA_VERSION
    assert fields["producer"].default == "storage"
