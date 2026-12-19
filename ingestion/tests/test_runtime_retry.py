"""Tests for the retry/backoff policy over typed provider errors."""

from __future__ import annotations

import asyncio

import pytest
from lattinus_ingestion.core.config import Settings
from lattinus_ingestion.core.errors import AuthenticationError, DiscoveryError, TransferError
from lattinus_ingestion.runtime import RetryPolicy

FAST = RetryPolicy(
    max_attempts=3,
    backoff_initial_seconds=0.0,
    backoff_max_seconds=0.0,
    jitter_seconds=0.0,
)


def test_retryable_error_is_retried_until_success() -> None:
    attempts = {"n": 0}

    async def operation() -> str:
        attempts["n"] += 1
        if attempts["n"] < 3:
            raise TransferError("transient")
        return "ok"

    assert asyncio.run(FAST.run(operation)) == "ok"
    assert attempts["n"] == 3


def test_discovery_error_is_retryable() -> None:
    attempts = {"n": 0}

    async def operation() -> str:
        attempts["n"] += 1
        raise DiscoveryError("transient")

    with pytest.raises(DiscoveryError):
        asyncio.run(FAST.run(operation))
    assert attempts["n"] == FAST.max_attempts


def test_non_retryable_error_is_raised_immediately() -> None:
    attempts = {"n": 0}

    async def operation() -> str:
        attempts["n"] += 1
        raise AuthenticationError("bad credentials")

    with pytest.raises(AuthenticationError):
        asyncio.run(FAST.run(operation))
    assert attempts["n"] == 1


def test_exhausted_retries_re_raise_the_last_error() -> None:
    async def operation() -> str:
        raise TransferError("still failing")

    with pytest.raises(TransferError):
        asyncio.run(FAST.run(operation))


def test_from_settings_maps_configuration() -> None:
    policy = RetryPolicy.from_settings(
        Settings(
            max_retries=5,
            retry_backoff_base_seconds=2.0,
            retry_backoff_max_seconds=30.0,
        )
    )
    assert policy.max_attempts == 5
    assert policy.backoff_initial_seconds == 2.0
    assert policy.backoff_max_seconds == 30.0
