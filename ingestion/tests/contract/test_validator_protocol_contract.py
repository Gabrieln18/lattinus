"""Contract test: the quality gate honors the validator seam.

The runtime depends on the structural ``ValidatorProtocol``. This test pins that
the concrete gate satisfies it and that the single-argument signature (the
staged artifact) does not drift.
"""

from __future__ import annotations

import inspect

from lattinus_ingestion.catalog import QualityGateValidator
from lattinus_ingestion.core.protocols import ValidatorProtocol


def test_validator_satisfies_protocol() -> None:
    assert isinstance(QualityGateValidator(), ValidatorProtocol)


def test_validate_takes_a_single_staged_artifact() -> None:
    params = list(inspect.signature(QualityGateValidator.validate).parameters)
    assert params == ["self", "artifact"]
