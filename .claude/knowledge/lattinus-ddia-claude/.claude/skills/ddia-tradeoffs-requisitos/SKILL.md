---
name: ddia-tradeoffs-requisitos
description: Trade-offs de arquitetura e requisitos não funcionais (DDIA 2ª ed., caps. 1-2). Use ao iniciar um módulo ou serviço, definir SLO/SLA, discutir desempenho, confiabilidade, escala, manutenção, cloud vs self-hosted, monólito vs microsserviços ou OLTP vs analítico.
---
# Trade-offs e requisitos

## Cap. 1: Trade-offs de arquitetura
- **Operacional x analítico**: o operacional faz leituras e escritas pontuais por chave, para usuários; o analítico varre e agrega grandes volumes, para análise e ciência de dados. Separar (warehouse, data lake) evita que um degrade o outro, ao custo de mover dados.
- **Registro x derivado**: o sistema de registro é a versão autoritativa; caches, índices, views e modelos são derivados e devem poder ser reconstruídos. Declare qual é qual e como cada derivado se atualiza.
- **Cloud x self-hosting**: serviço gerenciado troca controle e previsibilidade por menos operação e elasticidade. Pese competência da equipe, carga variável, lock-in e custo. Cloud native separa armazenamento (object store) de computação.
- **Distribuído x um nó**: distribua por tolerância a falhas, escala, latência geográfica, elasticidade ou exigência legal. Cada chamada de rede pode falhar. Se cabe em um nó, comece assim.
- **Microsserviços e serverless** resolvem sobretudo autonomia de equipes, com custo operacional e de consistência.
- **Lei e sociedade** são requisitos desde o projeto, inclusive a minimização de dados.

## Cap. 2: Requisitos não funcionais
- O estudo de caso das timelines de rede social mostra o trade-off entre trabalho na escrita (materializar) e na leitura (consultar), e como casos extremos (contas com muitos seguidores) pedem tratamento híbrido.
- **Desempenho**: throughput e tempo de resposta. Latência, serviço e fila não são a mesma coisa. Use p50, p95, p99; média esconde a cauda. Não tire média de percentis. Uma requisição com várias dependências amplifica a cauda. Retries sem backoff geram tempestade.
- **Confiabilidade**: falta (parte defeituosa) não é falha (sistema deixa de servir). Elimine pontos únicos de falha. Faltas de software são correlacionadas entre nós. Erro humano pede rollback, testes, deploy gradual e post-mortem sem culpa. Injete faltas para testar.
- **Escalabilidade**: não é um rótulo. Pergunte: se esta carga crescer X, o que satura? Compare memória compartilhada, disco compartilhado e shared-nothing. Não projete para ordens de grandeza hipotéticas.
- **Manutenibilidade**: operabilidade, simplicidade (boas abstrações contra complexidade acidental) e evolvabilidade (facilitar mudança, evitar o irreversível).

## Perguntas obrigatórias
Qual a carga hoje e em 12 meses? Qual percentil e qual limite? Quanto dado se pode perder (RPO) e quanto tempo parado (RTO)? O que é registro? O que é caro desfazer?

## No Lattinus [Inferência]
- Decomponha o SLA de 24 h em orçamento por etapa e meça o frescor do dado (aquisição até alerta), não só a latência de API.
- Parâmetros de carga úteis: cenas/dia, GB/cena, AOIs, talhões, leituras IoT/s, picos de reprocessamento.
- Edge e cloud com os mesmos contratos é evolvabilidade; teste as duas topologias.
