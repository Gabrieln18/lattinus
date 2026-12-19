"""Per-provider rate limiting.

Providers apply request budgets, so the runtime must pace its calls instead of
hammering an endpoint. The limiter enforces a minimum interval between calls to
one key (a provider), shared across the run, so retries and multi-asset
downloads respect the provider's rate limit.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Runtime
#
# File:         ratelimit.py
# Description:  Defines the per-key asynchronous rate limiter.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

import asyncio
import dataclasses
import time
from collections.abc import Hashable


@dataclasses.dataclass
class _Gate:
    """Per-key pacing state: a lock and the time of the last admitted call."""

    lock: asyncio.Lock
    min_interval_seconds: float
    last_call: float = 0.0


class RateLimiter:
    """Async limiter enforcing a minimum interval between calls, per key."""

    def __init__(self, *, min_interval_seconds: float = 0.0) -> None:
        self._min_interval = max(0.0, min_interval_seconds)
        self._gates: dict[Hashable, _Gate] = {}

    @property
    def min_interval_seconds(self) -> float:
        """The configured minimum interval between calls of the same key."""
        return self._min_interval

    def _gate_for(self, key: Hashable) -> _Gate:
        gate = self._gates.get(key)
        if gate is None:
            gate = _Gate(lock=asyncio.Lock(), min_interval_seconds=self._min_interval)
            self._gates[key] = gate
        return gate

    async def acquire(self, key: Hashable) -> None:
        """Wait until a call for *key* is allowed, then record it as taken."""
        gate = self._gate_for(key)
        async with gate.lock:
            elapsed = time.monotonic() - gate.last_call
            remaining = gate.min_interval_seconds - elapsed
            if remaining > 0:
                await asyncio.sleep(remaining)
            gate.last_call = time.monotonic()


__all__ = ["RateLimiter"]
