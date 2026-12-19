"""The Prefect flow composes the runtime cycle without changing it."""

from __future__ import annotations

import asyncio

from lattinus_ingestion.core.models.enums import AssetState
from lattinus_ingestion.orchestration.prefect import acquisition_flow, discover_task, stage_task


def test_flow_runs_the_full_cycle(make_connector, make_runtime) -> None:
    runtime = make_runtime()
    connector = make_connector()

    results = asyncio.run(acquisition_flow(runtime, connector))

    assert len(results) == 1
    assert results[0].metadata.state is AssetState.STAGED
    assert connector.download_calls == 1


def test_tasks_delegate_to_the_runtime(make_connector, make_runtime) -> None:
    runtime = make_runtime()
    connector = make_connector()

    items = asyncio.run(discover_task.fn(runtime, connector))
    assert len(items) == 1

    asset = asyncio.run(stage_task.fn(runtime, connector, items[0]))
    assert asset.metadata.state is AssetState.STAGED
