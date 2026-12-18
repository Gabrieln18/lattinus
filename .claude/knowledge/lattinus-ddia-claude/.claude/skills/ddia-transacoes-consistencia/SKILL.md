---
name: ddia-transacoes-consistencia
description: Transações, isolamento, falhas distribuídas, linearizabilidade e consenso (DDIA 2ª ed., caps. 8-10). Use em concorrência, retries, idempotência, filas de jobs, locks, leases, publicação de versão, timestamps, IDs, eleição de líder ou "exactly-once".
---
# Transações e consistência

## Cap. 8: Transações
- ACID: atomicidade (abortar tudo), consistência (invariantes da aplicação), isolamento, durabilidade (nunca absoluta).
- **Read committed**: sem leitura ou escrita suja. **Snapshot isolation/MVCC**: visão consistente; nomes variam entre bancos, verifique o seu.
- **Lost update**: operação atômica, `SELECT FOR UPDATE`, compare-and-set ou detecção automática.
- **Write skew e phantoms**: decisão baseada em leitura que outro invalida. Exige serializável, locks apropriados ou constraint.
- **Serializável**: execução serial (transações curtas), 2PL (bloqueio e deadlock), SSI (otimista; refaça abortos).
- **2PC** dá commit atômico, mas pode travar se o coordenador cai. Entre sistemas diferentes (XA) o custo operacional é alto.
- Processar mensagem uma única vez em efeito: registrar o ID junto do resultado, na mesma transação.

## Cap. 9: Problemas de sistemas distribuídos
- Falhas parciais. Sem resposta, não se sabe se a operação ocorreu.
- Timeout é uma escolha entre detectar tarde e acusar errado.
- Relógio de parede salta e diverge: não o use para ordenar causalidade; use relógio monotônico para durações.
- Processos pausam. Um nó não sabe sozinho se ainda detém um lease: o recurso protegido deve validar **fencing token**.
- Falhas bizantinas costumam estar fora do escopo de um datacenter próprio.
- Declare o modelo de sistema; separe safety (nunca acontece o ruim) de liveness (algo bom acontece).
- Métodos formais, testes aleatorizados, injeção de falhas e simulação determinística acham o que testes comuns não acham.

## Cap. 10: Consistência e consenso
- **Linearizabilidade**: comporta-se como cópia única, com garantia de recência. Útil para eleição de líder, unicidade e coordenação entre canais. Custa latência e, numa partição, disponibilidade.
- **IDs e relógios lógicos**: Lamport e híbridos ordenam causalmente, mas não bastam para garantir unicidade de um valor no momento da decisão.
- **Consenso** (Paxos, Raft e afins) equivale a problemas como CAS, log compartilhado e commit atômico. Precisa de maioria. Use um serviço pronto (ZooKeeper, etcd) ou as garantias do seu banco; não implemente.

## No Lattinus [Inferência]
- Publicar versão: transação com `UNIQUE(dataset, versao)` e `UPDATE ... WHERE state = 'VALIDATED'`, checando linhas afetadas.
- Chave de idempotência derivada de provedor + ID do produto + versão do processamento, não do horário.
- Separe horário de aquisição, ingestão e processamento, todos em UTC.
