---
name: ddia-replicacao-sharding
description: Replicação, sincronização offline/local-first e particionamento (DDIA 2ª ed., caps. 6-7). Use ao tratar réplicas, failover, multi-região, edge que sincroniza, conflitos, partition key, hot spots, multi-tenancy ou rebalanceamento.
---
# Replicação e sharding

## Cap. 6: Replicação
Replicação não é backup: apagamentos e corrupção também se propagam.
- **Um líder**: síncrona (durável, bloqueia) x assíncrona (rápida, pode perder escritas no failover). Novo seguidor: snapshot mais posição no log. Failover arrisca timeout mal ajustado e split brain.
- Logs: por comando, envio de WAL ou lógico (linha); o lógico facilita versões diferentes e CDC.
- **Atraso**: garanta, se o produto precisar, ler a própria escrita, leituras monotônicas e prefixo consistente.
- **Multi-líder**: várias regiões e clientes offline. **Sync engines e local-first**: cada dispositivo é uma réplica. Conflitos: evitar, last-write-wins (perde dados), mesclar manualmente, CRDT ou transformação operacional. Convergir não garante respeitar regra de negócio.
- **Sem líder**: quóruns w + r > n, read repair, hinted handoff, anti-entropia. Quórum sozinho não garante linearizabilidade.
- Escritas concorrentes: relação happens-before e vetores de versão.

## Cap. 7: Sharding
- Só particione quando um nó não bastar: traz roteamento, consultas em vários shards e transações distribuídas.
- **Por faixa**: bom para intervalos; risco de hot spot (tempo sequencial). **Por hash**: distribui, perde ordem. Não use hash módulo número de nós.
- Hot keys podem exigir tratamento próprio.
- Rebalanceamento automático ajuda, mas pode agravar uma sobrecarga; tenha controle humano.
- **Índice secundário local**: escrita simples, leitura em scatter/gather. **Global**: leitura dirigida, escrita afeta vários shards.
- Sharding por tenant isola clientes, mas tenants grandes desequilibram.

## No Lattinus [Inferência]
- Candidatas a chave: célula espacial + janela temporal, ou tenant. Valide com a distribuição real de AOIs; safra cria sazonalidade.
- Geometrias que cruzam células exigem regra (duplicar ou consultar vizinhas).
- Edge: observações de sensor como fatos imutáveis com ID único evitam a maioria dos conflitos. Configuração e firmware precisam de um dono claro.
- Object storage já replica bytes; ainda planeje backup, versionamento e exclusão acidental.
