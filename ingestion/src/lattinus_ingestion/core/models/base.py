"""Base classes and shared configuration for the Ingestion model vocabulary.

Two flavors are provided:

- ``LattinusModel``: strict, mutable models used for records that evolve over
  the asset lifecycle (e.g. ``AcquisitionMetadata``, whose ``state`` advances).

- ``ImmutableModel``: frozen value objects (identity, events, reports) that must
  never change once constructed.

"""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Core Models
#
# File:         base.py
# Description:  Defines the model base classes and shared configuration.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class LattinusModel(BaseModel):
    """Strict, mutable base for Ingestion records.

    - ``extra="forbid"``: unknown fields are rejected, not silently dropped.
    - ``str_strip_whitespace=True``: surrounding whitespace is normalized away.
    - ``validate_assignment=False``: assignment is cheap; construct to validate.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        validate_assignment=False,
        use_enum_values=False,
    )


class ImmutableModel(BaseModel):
    """Frozen base for value objects (identity, events, reports).

    ``frozen=True`` makes every field read-only after construction.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        validate_assignment=False,
        frozen=True,
        use_enum_values=False,
    )
