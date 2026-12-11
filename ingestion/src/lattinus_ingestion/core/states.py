"""Asset state machine: the valid transition map and its guards.

The enum lives in ``core.models.enums`` (shared vocabulary); this module owns the
behaviour: which transitions are legal and how an illegal one is rejected.
"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Core
#
# File:         states.py
# Description:  Defines the asset state machine and its transition guards.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

from lattinus_ingestion.core.models.enums import AssetState

# Valid transitions as DATA (map[AssetState -> set[AssetState]]).
# Any transition not listed here MUST be rejected with InvalidStateTransitionError.
#
# Notes:
# - DISCOVERED is the entry state (no previous state required).
# - RETRYING preserves the previous state; on success it returns to the origin.
# - PUBLISHED, QUARANTINED and FAILED are terminal (corrections produce a new asset).
_VALID_TRANSITIONS: dict[AssetState, set[AssetState]] = {
    AssetState.DISCOVERED: {
        AssetState.STAGED,
        AssetState.RETRYING,
        AssetState.QUARANTINED,
        AssetState.FAILED,
    },
    AssetState.STAGED: {
        AssetState.VALIDATED,
        AssetState.RETRYING,
        AssetState.QUARANTINED,
        AssetState.FAILED,
    },
    AssetState.VALIDATED: {
        AssetState.PERSISTED,
        AssetState.RETRYING,
        AssetState.QUARANTINED,
        AssetState.FAILED,
    },
    AssetState.PERSISTED: {AssetState.PUBLISHED, AssetState.RETRYING, AssetState.FAILED},
    AssetState.PUBLISHED: set(),  # terminal — no exit
    AssetState.RETRYING: {
        AssetState.STAGED,
        AssetState.VALIDATED,
        AssetState.PERSISTED,
        AssetState.QUARANTINED,
        AssetState.FAILED,
    },
    AssetState.QUARANTINED: set(),  # terminal — no exit without intervention
    AssetState.FAILED: set(),  # terminal — no exit without intervention
}


def get_valid_next_states(current: AssetState) -> set[AssetState]:
    """Return the set of valid next states from *current*.

    Args:
        current: The current operational state.

    Returns:
        A (possibly empty) set of allowed next states.
    """
    return _VALID_TRANSITIONS[current]


def can_transition(current: AssetState, target: AssetState) -> bool:
    """Return ``True`` if transitioning from *current* to *target* is allowed."""
    return target in _VALID_TRANSITIONS.get(current, set())


def assert_can_transition(current: AssetState, target: AssetState) -> None:
    """Raise ``InvalidStateTransitionError`` unless the transition is valid.

    The import is deferred to avoid a circular import: ``core.errors`` imports
    from ``core.models.enums``, so ``states`` cannot import ``errors`` at module
    level.
    """
    if not can_transition(current, target):
        from lattinus_ingestion.core.errors import InvalidStateTransitionError  # noqa: PLC0415

        raise InvalidStateTransitionError(current=current, target=target)
