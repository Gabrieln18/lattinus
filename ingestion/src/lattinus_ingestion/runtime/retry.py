"""Retry and backoff policy for provider operations.

The provider adapter raises typed errors and performs no retry; deciding whether
a failure is worth retrying is the runtime's call. The policy below wraps an
operation in bounded exponential backoff with jitter and retries only the errors
that can resolve on their own — a discovery or transfer failure is transient,
whereas an authentication failure is a deterministic configuration problem.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Runtime
#
# File:         retry.py
# Description:  Defines the retry/backoff policy for provider operations.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

import dataclasses
from collections.abc import Awaitable, Callable
from typing import TypeVar

from tenacity import (
    AsyncRetrying,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential_jitter,
)

from lattinus_ingestion.core.config import Settings
from lattinus_ingestion.core.errors import DiscoveryError, TransferError

T = TypeVar("T")

# Errors that may resolve on their own. Deterministic failures (authentication,
# validation) are deliberately excluded.
_RETRYABLE: tuple[type[BaseException], ...] = (DiscoveryError, TransferError)


@dataclasses.dataclass(frozen=True)
class RetryPolicy:
    """Bounded exponential backoff over the retryable provider errors."""

    max_attempts: int = 3
    backoff_initial_seconds: float = 1.0
    backoff_max_seconds: float = 60.0
    jitter_seconds: float = 1.0

    @classmethod
    def from_settings(cls, settings: Settings) -> RetryPolicy:
        """Build the policy from layer configuration."""
        return cls(
            max_attempts=max(1, settings.max_retries),
            backoff_initial_seconds=settings.retry_backoff_base_seconds,
            backoff_max_seconds=settings.retry_backoff_max_seconds,
        )

    async def run(self, operation: Callable[[], Awaitable[T]]) -> T:
        """Run *operation*, retrying the retryable errors; re-raise when exhausted."""
        async for attempt in AsyncRetrying(
            stop=stop_after_attempt(max(1, self.max_attempts)),
            wait=wait_exponential_jitter(
                initial=self.backoff_initial_seconds,
                max=self.backoff_max_seconds,
                jitter=self.jitter_seconds,
            ),
            retry=retry_if_exception_type(_RETRYABLE),
            reraise=True,
        ):
            with attempt:
                return await operation()
        raise AssertionError("retry loop exited without a result")  # pragma: no cover


__all__ = ["RetryPolicy"]
