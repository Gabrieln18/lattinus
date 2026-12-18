---
name: ddia-pipelines-derivados
description: Batch, stream, CDC, dados derivados e correção fim a fim (DDIA 2ª ed., caps. 11-13). Use ao desenhar ingestão, transformação, medalhão, reprocessamento, backfill, brokers, eventos, joins temporais, views, índices ou publicação de resultados.
---
# Pipelines e dados derivados

## Cap. 11: Batch
- Filosofia Unix: entradas imutáveis, etapas componíveis, saída nova. Permite repetir e depurar.
- Ordenação em disco supera agregação em memória quando os dados não cabem.
- Armazenamento (sistema de arquivos distribuído, object store) + orquestração (agendamento, alocação, retry).
- MapReduce é a base conceitual; motores de dataflow reduzem I/O intermediário. **Shuffle** é o passo caro. Joins: sort-merge, broadcast hash, hash particionado. Trate chaves quentes (skew).
- Usos: ETL, analítica, preparo de dados de ML, DataFrames e publicação de derivados. Não grave registro a registro no banco de produção a partir do job; publique em bloco e troque atomicamente.

## Cap. 12: Stream
- Brokers tradicionais (ack e remoção) x **baseados em log** (partições, offsets, releitura; ordem só dentro da partição). Consumidores lentos pedem descarte, buffer ou backpressure.
- **Escrita dupla** diverge. Prefira CDC ou um log como origem. Outbox transacional é uma forma comum de aplicar isso.
- Imutabilidade dá auditoria e reconstrução; custa retenção e exclusão.
- **Tempo do evento x do processamento**. Janelas: fixas, saltitantes, deslizantes, de sessão. Defina o que fazer com atrasados.
- Joins: stream-stream, stream-tabela, tabela-tabela; o estado muda no tempo.
- Tolerância a falhas: microbatch, checkpoint, transação, idempotência.

## Cap. 13: Filosofia de streaming
- Integre ferramentas especializadas derivando dados de um fluxo ordenado, não coordenando escritas paralelas.
- "Desmontar o banco": índices, caches e views são derivações que você compõe.
- **Argumento fim a fim**: garantias de TCP ou do banco não evitam duplicata criada pelo cliente; o ID da operação precisa atravessar o caminho todo.
- Separe **tempestividade** (ver atualizado) de **integridade** (sem perda nem corrupção). Atraso se recupera; corrupção, não.
- Nem toda restrição exige coordenação síncrona; às vezes compensar depois é aceitável.
- Confie, mas verifique: auditorias, checksums, reconciliação.

## Checklist
Entrada imutável e retida? Saída versionada? Rodar duas vezes dá o mesmo efeito? Como fazer backfill sem afetar o online? Onde vai o registro inválido? Como reconciliar?

## No Lattinus [Inferência]
- Bronze imutável; Silver e Gold reconstruíveis, identificando entradas, código, parâmetros e modelo.
- Commit em duas fases lógicas: escrever objetos em prefixo novo, depois publicar manifesto/ponteiro.
- Reconciliador periódico entre Storage, Data Management e Catalog.
- Cenas por passagem pedem batch; sensores e alertas podem pedir stream. Decida pelo prazo, não pela ferramenta.
