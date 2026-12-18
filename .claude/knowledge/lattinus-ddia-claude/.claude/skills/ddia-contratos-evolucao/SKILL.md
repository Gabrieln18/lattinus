---
name: ddia-contratos-evolucao
description: Codificação, compatibilidade de schema e fluxo de dados (DDIA 2ª ed., cap. 5). Use ao criar ou alterar contrato de dados, API, evento, mensagem, migração, serialização, versão de SDK ou workflow Prefect.
---
# Contratos e evolução (cap. 5)

- Em deploy gradual, versões antigas e novas convivem. **Compatibilidade retroativa**: código novo lê dado antigo. **Compatibilidade futura**: código antigo lê dado novo, sem destruir campos que não conhece.
- Dados vivem mais que o código.
- Evite formatos específicos de linguagem (ex.: pickle): acoplamento e risco de segurança.
- **JSON/XML/CSV**: legíveis, com ambiguidades de tipos e números; JSON Schema ajuda.
- **Protocol Buffers**: tags numéricas; nunca reutilize uma tag; campos novos devem ser toleráveis quando ausentes.
- **Avro**: resolve o schema do escritor contra o do leitor; adicionar ou remover campo exige default.
- Schemas servem de documentação, validação de compatibilidade e geração de código.

## Modos de fluxo
- **Banco**: quem escreve e quem lê podem estar em versões diferentes. Migrações em etapas: expandir, migrar, contrair.
- **REST/RPC**: chamada remota não é função local: pode expirar sem você saber se executou. Exija timeout e idempotência; versione a API.
- **Execução durável e workflows**: o motor registra o progresso e reexecuta após falha. Efeitos externos precisam ser idempotentes; o código do workflow precisa de determinismo conforme o motor; mudar workflow em andamento é problema de compatibilidade.
- **Eventos**: broker desacopla produtor e consumidor; o schema do evento é contrato público.

## Checklist de mudança
Quem produz e consome? Leitor antigo aceita? Leitor novo lê o histórico? Campo tem default? Há teste de contrato? Como reverter?

## No Lattinus [Inferência]
- `Dataset`, IF-001 e EVT-001 precisam de versão e regra de compatibilidade escrita.
- Unidades, CRS, ordem dos eixos, nodata, escala/offset e fuso são parte do contrato, não metadado opcional.
- Mudança de significado (nova correção atmosférica) pede nova versão mesmo com schema igual.
- Confirme na documentação o que o Prefect garante em retomada; retry de task não equivale a execução durável completa.
