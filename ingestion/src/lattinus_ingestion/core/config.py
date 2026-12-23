"""Application settings via pydantic-settings.

Configuration is loaded from environment variables (and ``.env``, if present)
and injected into components — no hard-coded secrets (Twelve-Factor). All fields
have safe defaults suitable for testing.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Core
#
# File:         config.py
# Description:  Loads ingestion-layer configuration from the environment.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Ingestion-layer configuration, injected into components."""

    model_config = SettingsConfigDict(
        env_prefix="LATTINUS_INGESTION_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="forbid",
    )

    # --- General ---
    log_level: str = "INFO"
    task_id: str = ""

    # --- Retry policy ---
    max_retries: int = 3
    retry_backoff_base_seconds: float = 1.0
    retry_backoff_max_seconds: float = 60.0

    # --- Staging ---
    staging_dir: str = "/tmp/lattinus-ingestion-staging"

    # --- Safety limits (checksum/format/size gate) ---
    max_asset_size_bytes: int = 10 * 1024 * 1024 * 1024  # 10 GB
    max_metadata_size_bytes: int = 1 * 1024 * 1024 * 1024  # 1 GB

    # --- Quality gate ---
    min_asset_size_bytes: int = 1
    # Empty means "accept any declared format"; a non-empty list restricts the
    # gate to those canonical format values.
    accepted_formats: list[str] = []
    # None means "do not enforce a cloud-cover ceiling".
    max_cloud_cover_pct: float | None = None

    # --- Quarantine ---
    quarantine_dir: str = "/tmp/lattinus-ingestion-quarantine"

    # --- Storage (Bronze) ---
    # Root the reference storage adapter persists into. The physical layout of
    # Bronze is the storage's concern; the Ingestion layer only passes this seam.
    storage_root: str = "/tmp/lattinus-ingestion-bronze"

    # --- Telemetry ---
    otel_enabled: bool = False
    otel_exporter_endpoint: str = ""
    prometheus_enabled: bool = False
    prometheus_port: int = 9090
