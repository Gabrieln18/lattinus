"""Tests for the run-scoped staging layout and its checksum helper."""

from __future__ import annotations

import hashlib
import pathlib

from lattinus_ingestion.runtime import StagingArea, sha256_file


def test_sha256_file_matches_hashlib(tmp_path: pathlib.Path) -> None:
    path = tmp_path / "payload.bin"
    path.write_bytes(b"abc")
    assert sha256_file(path) == hashlib.sha256(b"abc").hexdigest()


def test_file_for_sanitizes_the_name(staging: StagingArea) -> None:
    path = staging.file_for("asset-1", "../../evil/../name.bin")
    assert path.parent == staging.directory_for("asset-1")
    assert path.name == "name.bin"


def test_default_file_name_is_payload(staging: StagingArea) -> None:
    assert staging.file_for("asset-1").name == "payload"


def test_is_staged_and_verify(staging: StagingArea) -> None:
    path = staging.file_for("asset-1")
    assert staging.is_staged(path) is False
    path.parent.mkdir(parents=True)
    path.write_bytes(b"data")
    assert staging.is_staged(path) is True
    assert staging.verify(path, hashlib.sha256(b"data").hexdigest()) is True
    assert staging.verify(path, "0" * 64) is False


def test_remove_deletes_file_or_asset_directory(staging: StagingArea) -> None:
    path = staging.file_for("asset-1")
    path.parent.mkdir(parents=True)
    path.write_bytes(b"data")
    staging.remove(path.parent)
    assert path.parent.exists() is False


def test_clear_removes_the_whole_root(staging: StagingArea) -> None:
    path = staging.file_for("asset-1")
    path.parent.mkdir(parents=True)
    path.write_bytes(b"data")
    staging.clear()
    assert staging.root.exists() is False
