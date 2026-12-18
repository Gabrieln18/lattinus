# Contexto do Lattinus
Extraído do Notion em 16/12/2026. É um retrato: confirme antes de decidir. Vários documentos estão como proposta.

## Propósito (Briefing Visão 360 V1, 29/06/2026)
Processar dados de observação da Terra (SAR, óptico, clima, IoT) em produtos para o agronegócio, começando pelo Vale do São Francisco. Alerta ao produtor em menos de 24 h. Metas por etapa: aquisição→Bronze < 2 h; ARD < 4 h por cena IW; análise < 6 h por AOI.

## Módulos (página Arquitetura da Plataforma)
Data Ingestion, Data Transformation (engines Jaguar e Mirage), Metadata Catalog, Data Management, Observability, Managed Storage (S3), Colab (hipótese), Edge/Operations (hipótese), SDK, Platform Management, Serving API, AI & Intelligence, WebUI, CLI.
O Briefing V1 usa outra divisão (L1–L10). Em conflito, pergunte qual vale.

## Decisões e propostas
- V1: COG (2D), Zarr (n-D), Iceberg, STAC, DVC, Prefect, Dask+Xarray (raster), Apache Sedona (vetorial em escala), FastAPI, TiTiler, PyTorch+TorchGeo, medalhão Bronze/Silver/Gold.
- Ingestion (ARQ-001 v2.0, PROPOSED): conectores com contrato comum; monólito local/edge ou cloud sem mudar contratos; persistência só via SDK; evento EVT-001; retry, circuit breaker, quarentena, `idempotency_key`, `correlation_id`.
- Data Management (proposta): control plane do `Dataset` (identidade, contrato, versão, qualidade, lineage, publicação); PostgreSQL; REST primeiro, broker depois; OpenLineage; versão imutável após publicação; nenhum módulo acessa o banco de outro.
- Ciclo de vida: DISCOVERED → INGESTED → VALIDATING → VALIDATED → PUBLISHED → DEPRECATED → ARCHIVED.

## Pontos em aberto no Briefing V1 (checar se já foram decididos)
Retenção de SLC (a fase não se recupera a partir de GRD); critério Dask/Sedona (`AnalyticsRouter`); acesso dos agentes Genesis (API ou Gold direto); rastreamento de experimentos; `InferenceEngine`; pipeline de ground truth; contratos de schema entre camadas.

## Riscos que merecem revisão [Inferência]
1. Gravar no Storage e depois registrar no Data Management/Catalog é uma escrita dupla: falha no meio deixa órfãos ou registros sem dados.
2. Um cubo Zarr tem muitos objetos: leitores podem ver escrita parcial se não houver um commit explícito (manifesto, ponteiro de versão).
3. Publicação e criação de versão concorrentes podem gerar versão duplicada ou transição inválida.
4. Edge offline com sincronização posterior traz conflitos e relógios divergentes.
5. O SLA de 24 h pode não exigir Kafka+Flink no MVP; meça antes.
