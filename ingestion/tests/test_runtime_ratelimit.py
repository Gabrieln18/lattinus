"""Tests for the per-key asynchronous rate limiter."""

from __future__ import annotations

import asyncio
import time

from lattinus_ingestion.runtime import RateLimiter


def _elapsed(coro_factory) -> float:
    async def run() -> float:
        start = time.monotonic()
        await coro_factory()
        return time.monotonic() - start

    return asyncio.run(run())


def test_zero_interval_does_not_delay() -> None:
    limiter = RateLimiter()

    async def calls() -> None:
        for _ in range(3):
            await limiter.acquire("provider")

    assert _elapsed(calls) < 0.05


def test_positive_interval_paces_same_key() -> None:
    limiter = RateLimiter(min_interval_seconds=0.08)

    async def calls() -> None:
        await limiter.acquire("provider")
        await limiter.acquire("provider")

    assert _elapsed(calls) >= 0.07


def test_keys_are_independent() -> None:
    limiter = RateLimiter(min_interval_seconds=0.1)

    async def calls() -> None:
        await limiter.acquire("alpha")
        await limiter.acquire("beta")

    assert _elapsed(calls) < 0.05
