# Project Context

## Mission and dual purpose
Lattinus democratizes analytical capabilities (EO imagery, SAR, time series) that are today
privileged to large agribusiness groups, delivering them to small and medium fruit growers in the
São Francisco Valley. The project combines commercial sustainability with measurable social impact.
Technical decisions should serve that: reliability, cost-awareness, and clear, explainable outputs.

## Product ecosystem
Lattinus is an integrated ecosystem: processing at scale + data-driven consulting + (hypothetical)
edge hardware (Omnilink Edge). Software layers are documented as 14 platform layers (see CLAUDE.md).

## Data flow (target)
```
Provider -> Connector -> Runtime -> Staging -> Quality Gate -> Lattinus SDK -> Managed Storage -> Bronze
                                                                                     |
                                                       Transformation (Jaguar / Mirage) -> Silver/Gold (future)
```
Medallion naming: Bronze (raw, validated), Silver/Gold are **out of scope** until later cycles.

## Milestones (Data Ingestion)
| ID | Name | Outcome |
|----|------|---------|
| M00 | Repository Foundation | uv workspace, Ruff, pytest, smoke test |
| M01 | Ingestion Core | provider-independent models, contracts, config, identity, state |
| M02 | First Provider Connector | Sentinel-2 via `BaseConnector` |
| M03 | Acquisition Runtime | discovery, transfer, staging, retry/backoff, rate limit, checksum, idempotency (Prefect enters here) |
| M04 | Quality Gate | integrity checks; invalid assets go to auditable quarantine |
| M05 | Storage Integration | persist to Bronze **only via Lattinus SDK** |
| M06 | First Data Pipeline | one Sentinel-2 product: discovered, acquired, validated, deterministically identified, persisted, retrievable, tested, documented |

Work one milestone at a time. A milestone is done only when its acceptance criterion **works**, not when tasks are ticked.

## Out of scope this cycle
All providers, generic streaming, public API, GUI, global catalog, transformations, Silver/Gold,
distributed workers, microservices.

## Hypotheses (do not implement as if decided)
Lattinus Colab Service (Collaboratory), Lattinus Edge Service (Operations), Omnilink Edge hardware.
