---
name: ddia-modelos-armazenamento
description: Modelos de dados, linguagens de consulta, motores de armazenamento e índices (DDIA 2ª ed., caps. 3-4). Use ao modelar entidades, escolher banco ou formato, indexar, otimizar consultas, trabalhar com PostGIS, Parquet, Iceberg, COG, Zarr, séries temporais, busca textual ou vetorial.
---
# Modelos e armazenamento

## Cap. 3: Modelos de dados
- **Relacional**: joins e relações muitos-para-um e muitos-para-muitos.
- **Documento**: árvore lida inteira, localidade, schema na leitura; sofre quando as relações crescem.
- **Grafo** (property graph/Cypher, triplas/SPARQL, Datalog, CTE recursiva em SQL): quando as conexões são o objeto da consulta.
- **Normalizar** dá uma fonte única e escritas simples; **desnormalizar** acelera leitura e cria dado derivado a manter.
- **Estrela e floco de neve**: fatos e dimensões para analítica.
- **GraphQL**: o cliente escolhe o formato da resposta, com limites sobre o que pode consultar.
- **Event sourcing e CQRS**: eventos imutáveis como registro, visões de leitura derivadas. Custos: versionar eventos, reprocessar de forma determinística, apagar dados pessoais.
- **DataFrames, matrizes e arrays**: ponte entre dados tabulares, ML e dados científicos.

## Cap. 4: Armazenamento e recuperação
- Todo índice acelera leitura e cobra na escrita e no espaço.
- **LSM**: log e memtable, SSTables ordenadas, compactação, Bloom filters. Bom para escrita; vigie a compactação.
- **B-tree**: páginas atualizadas no lugar, com WAL. Leitura previsível; padrão relacional.
- Compare amplificação de escrita, leitura e espaço com a sua carga, medindo.
- Índices secundários, clusterizados e de cobertura; bancos em memória.
- **Analítico**: armazenamento colunar, compressão, ordenação, execução vetorizada ou compilada, views materializadas e cubos. Warehouses cloud separam formato de arquivo, formato de tabela, catálogo e motor de consulta.
- **Índices multidimensionais** (R-tree, curvas de preenchimento de espaço): consultas por várias dimensões ao mesmo tempo, como latitude e longitude.
- **Texto completo**: índice invertido. **Vetorial**: busca semântica por embeddings; índice exato (flat) ou aproximado (IVF, HNSW), trocando recall por velocidade.

## Como decidir
Liste as consultas reais, proporção leitura/escrita, seletividade, tamanho do item, relações e padrão de atualização. Só depois escolha o motor.

## No Lattinus [Inferência]
- PostgreSQL para estado de controle; object store para os bytes; catálogo STAC para descoberta.
- Chunking de Zarr e tiles de COG são decisão de índice: alinhe ao acesso (série temporal por talhão x mapa de uma data). Os dois padrões podem pedir duas materializações.
- Particione tabelas por tempo e região somente se os filtros usarem essas colunas; evite muitos arquivos pequenos.
- Lineage simples cabe em tabelas e CTE recursiva; não adote banco de grafos sem consultas que exijam.
- Embeddings (Clay/Prithvi) são derivados: guarde versão do modelo para reconstruir o índice.
