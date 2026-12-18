---
name: ddia-responsabilidade-dados
description: Ética, privacidade e responsabilidade em sistemas de dados (DDIA 2ª ed., cap. 14 e parte do cap. 1). Use ao coletar dados de produtores, talhões, localização ou sensores, definir retenção, compartilhar dados, ou lançar modelos e alertas que influenciam decisões.
---
# Fazer a coisa certa (cap. 14)

- **Análise preditiva** afeta a vida das pessoas; viés nos dados vira viés automatizado.
- **Responsabilidade**: quem responde pelo erro? Há explicação, contestação e correção?
- **Ciclos de retroalimentação**: a previsão muda o comportamento que depois treina o modelo.
- **Privacidade e rastreamento**: coleta vira vigilância; consentimento sem escolha real é frágil.
- **Dados como ativo e poder**: também são passivo (vazamento, venda, mudança de controle).
- A analogia com a Revolução Industrial: custos sociais pedem prática e regulação, não só mercado.
- Lei (o livro discute a GDPR) e autorregulação: coletar o necessário, para finalidade declarada, e apagar.

## Perguntas
Que dado é pessoal? Para qual finalidade? Por quanto tempo? Como apagar também dos derivados, backups e logs imutáveis? Quem pode ver? Qual o dano de um alerta errado ou ausente?

## No Lattinus [Inferência]
- Limite de talhão ligado a um produtor pode identificar uma pessoa: avalie sob a LGPD com apoio jurídico.
- Todo alerta deve levar `confidence_score`, `model_version` e data dos dados.
- Meça erro por porte de produtor e cultura; agricultor familiar não pode ficar com o pior modelo.
- Ground truth de colheita precisa de consentimento e finalidade definidos.
- Planeje exclusão (ex.: chaves por titular) antes de gravar dados pessoais em armazenamento imutável.
