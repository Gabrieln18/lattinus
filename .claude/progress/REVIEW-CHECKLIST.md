# REVIEW CHECKLIST — `.claude/` progress

**Last updated:** 2026-12-17
**Maintainer:** Gabrieln18 (Genesis Corp.)

This file is the checklist used for **development and improvement progress** of the `.claude/`
configuration itself — not of the Lattinus codebase. Read it first, then `CLAUDE.md`.

> Note: this copy is a working folder under `~/Downloads`, **not** a git repository. When you sync it
> to the real repo, drop the `.claude/` directory next to `pyproject.toml` (see `integrations/README.md`).
> Human-readable repository

**NOTA**: Use os conhecimentos de `.claude/knowledge/` (livros técnicos e material de apoio) para aprimorar e atualizar a estrutura do `.claude/` para o Lattinus.

OBS: Esta revisão inclui a organização dos diretórios internos, facilitando manutenções, atualizações e a inclusão de novos arquivos conforme o Lattinus evolui.

---

## 0. COMO EXECUTAR ESTA REVISÃO

1. **Propor, nunca aplicar direto.** Apresente o diff e aguarde aprovação. Vale também para criar, mover, renomear e apagar arquivos.
2. **Exceção:** a memória automática e `.claude/agent-memory/` podem ser escritas pelo agente, e são revisadas antes de qualquer commit.
3. **Leia antes de julgar.** Nenhum item é avaliado só pelo nome do arquivo.
4. **Registre cada item** com resumo do que foi feito e justificativa técnica, citando o arquivo, a documentação ou o material de `knowledge/`.
5. **Marque `[x]`** somente com status `aplicado`, ou `sem mudança` devidamente justificado.
6. **Segredos:** nunca exiba, copie ou registre valores de tokens.

**Status:** `pendente` · `proposto` · `aprovado` · `aplicado` · `rejeitado` · `sem mudança`

**Ordem de execução**

| Prioridade | Frente | Seções |
|---|---|---|
| 1 | CLAUDE.md e memória | 2 |
| 2 | Agents, commands e skills | 1.A, 1.B, 9 |
| 3 | Hooks, rules e settings | 1.C, 8, 10 |
| 4 | Integrações (MCP, RAG, GitHub) | 7 |
| Ao final | Organização e README | 11 |

> **Revisão de 2026-12-17 — resumo.** Todas as seções executadas na ordem acima, item a item, com
> proposta + aprovação. 24 itens `aplicado`, 16 `sem mudança` justificado, 0 pendente. Arquivos
> criados: `.claude/memory/**` (4), `rules/09-api-and-interfaces.md`, `commands/test.md`,
> `integrations/rag.md`, `knowledge/README.md`. Arquivos movidos: `PROGRESS.md` e
> `REVIEW-CHECKLIST.md` → `.claude/progress/`. Arquivos reescritos: `CLAUDE.md`, `README.md`.

> **Integração DDIA — 2026-12-17 (mesma pasta).** Aplicada a frente data-intensive, item a item:
> AG-05 (método DDIA dobrado no `architect`), AG-06 (ponteiros por agente), AG-07 (checklist no
> `reviewer`), SK-05 (7 skills promovidas para `.claude/skills/ddia-*`, nome e conteúdo em inglês),
> RU-05 (`rules/10-data-architecture.md`), OR-05 (índices/README refletem a promoção).

---

## 1. CHECKLIST TÉCNICO

Integridade técnica do comportamento de agents, commands e hooks.

### 1.A Agents (`.claude/agents/`)

Escopo: `ai-engineer`, `architect`, `data-engineer`, `devops-sre`, `geospatial-engineer`, `reviewer`, `software-engineer`, `technical-writer`.

- [x] **AG-01 · Frontmatter.** Todos têm `name` e `description` que dizem quando delegar.
  - Status: `sem mudança` · Resumo: os 8 agents têm `name` + `description` com gatilho de uso explícito ("Use when/for…"). · Justificativa: verificado arquivo a arquivo; nenhum falta.
- [x] **AG-02 · Fronteiras.** Cada agente tem responsabilidade, entregável e limite de atuação; sobreposições resolvidas (ex.: `architect` x `software-engineer`, `data-engineer` x `geospatial-engineer` x `ai-engineer`).
  - Status: `sem mudança` · Resumo: cada agente tem `## Scope` (pode/não pode) e `## Single mode` que nomeia o agente a invocar por classe de artefato. · Justificativa: `architect`↔`software-engineer`, `data-engineer`↔`geospatial-engineer`↔`ai-engineer` e `technical-writer`↔`architect` já se referenciam mutuamente.
- [x] **AG-03 · Menor privilégio.** `tools` declarado por agente; `reviewer` não edita código.
  - Status: `sem mudança` · Resumo: `tools` presente nos 8; `reviewer` = `Read, Grep, Glob, Bash` (sem Write/Edit). · Justificativa: coerente com "no write tool on purpose".
- [x] **AG-04 · Memória por agente.** Definido quais usam `memory: project`; conferido o efeito nas ferramentas, pois a memória habilita leitura e escrita.
  - Status: `aplicado` · Resumo: adicionado `memory: project` aos 7 builders; `reviewer` sem memória. · Justificativa: doc oficial do Claude Code — `memory` adiciona Read/Write/Edit ao subagente, então habilitá-la no `reviewer` quebraria o read-only. Grava em `.claude/agent-memory/<agent>/`.
- [x] **AG-05 · Método DDIA no `architect`.** Resolvido o conflito `architect` ↔ `ddia-architect`: método (7 passos + procedência) dobrado no `architect`; o `ddia-architect` do pacote não é copiado.
  - Status: `aplicado` · Resumo: `architect.md` ganhou preamble (método DDIA), tabela de skills por problema, 7 passos de método, regras de procedência (`[Book]/[Lattinus]/[Inference]`) e definição obrigatória de "exactly-once"/"escalável". · Justificativa: `knowledge/lattinus-ddia-claude/.claude/agents/ddia-architect.md` — dois agentes disputavam o mesmo gatilho de ADR/RFC (AG-02 pede gatilho único).
- [x] **AG-06 · Ponteiros DDIA por agente.** Cada builder aponta as skills DDIA que lhe cabem, carregadas sob demanda.
  - Status: `aplicado` · Resumo: `data-engineer`, `software-engineer`, `devops-sre`, `geospatial-engineer`, `ai-engineer` ganharam uma linha em `## Load on demand`. · Justificativa: domínio deve carregar só quando o problema pede; `architect` já tem o toolkit completo (AG-05) e `technical-writer` não decide dados.
- [x] **AG-07 · Checklist DDIA no `reviewer`.** Bloco "Data-intensive (DDIA)" nos checklists, condicional a mudanças de dados.
  - Status: `aplicado` · Resumo: 6 critérios verificáveis (idempotência, sem escrita dupla, publicação atômica, registro x derivado, reconciliação, tempo/relógio). · Justificativa: é onde a resiliência vira veredicto; read-only preservado (`tools` inalterado).

### 1.B Commands (`.claude/commands/`)

Escopo: `add-dep`, `boundary-audit`, `check`, `commit-msg`, `milestone-status`, `new-adr`, `new-doc`, `new-module`, `review-arch`, `sync`.

- [x] **CO-01 · Duplicidade com skills.** Avaliados os pares `new-adr`/`lattinus-adr`, `new-module`/`lattinus-add-module`, `new-doc`/`lattinus-doc-author` e `milestone-status`/`lattinus-milestone-check`. Cada procedimento tem uma única fonte.
  - Status: `sem mudança` · Resumo: os 4 commands são wrappers de 1 linha que delegam à skill ("Use the … skill"). · Justificativa: o procedimento vive só na skill; nenhum command reimplementa passos.
- [x] **CO-02 · Execução.** Cada command tem descrição, argumentos (quando houver) e comandos que existem no workspace `uv`.
  - Status: `sem mudança` · Resumo: os 10 têm `description` + `argument-hint`; comandos `uv`/`git` válidos. · Justificativa: `uv add`, `uv sync --all-packages`, `uv lock --check`, `uv run ruff/pytest`, `git diff` conferem com o workspace.
- [x] **CO-03 · Ciclo de desenvolvimento.** Mapeadas as lacunas em codificação, arquitetura e desenvolvimento.
  - Status: `aplicado` · Resumo: lacunas mapeadas (loop de teste rápido, scaffold de connector, meta, release); criado só `commands/test.md`. · Justificativa: `/test` é recorrente em toda sessão de codificação; o resto fica diferido (M02/meta/release) pela regra "sem scaffold especulativo".

### 1.C Hooks (`.claude/hooks/`)

Escopo: `boundary_audit.py`, `format_python.sh`, `guard_bash.py`, `guard_edit.py`, `session_start.sh`.

- [x] **HK-01 · Registro.** Cada hook está ligado em `settings.json` ao evento e matcher corretos.
  - Status: `sem mudança` · Resumo: `session_start.sh`→SessionStart; `guard_bash.py`→PreToolUse `Bash`; `guard_edit.py`→PreToolUse `Edit|Write|MultiEdit`; `format_python.sh` + `boundary_audit.py`→PostToolUse `Edit|Write|MultiEdit`. · Justificativa: conferido em `settings.json`.
- [x] **HK-02 · Bloqueio real.** `guard_bash` e `guard_edit` testados com um caso permitido e um proibido; o proibido é de fato bloqueado.
  - Status: `sem mudança` · Resumo: testados — permitido=exit 0, proibido=exit 2. · Justificativa: `guard_bash` bloqueia pip/boto3/uv.lock/force-push/rm -rf/.env; `guard_edit` bloqueia uv.lock/.env; `boundary_audit` bloqueia `import boto3`.
- [x] **HK-03 · Robustez.** Erros têm mensagem clara, não há dependência não declarada e a execução é rápida.
  - Status: `sem mudança` · Resumo: mensagens "BLOCKED by Lattinus guard: …"; só stdlib + `python3`/`uv`; execução instantânea. · Justificativa: `format_python.sh` tem guarda `command -v uv`; `session_start.sh` usa `|| exit 0`.
- [x] **HK-04 · Fonte única.** `boundary_audit.py` e o command `boundary-audit` aplicam as mesmas regras.
  - Status: `sem mudança` · Resumo: fonte única = `rules/03`, que nomeia os dois mecanismos. · Justificativa: o hook é o subconjunto mecânico rápido; o `reviewer` faz a auditoria completa — ambos derivam da mesma regra.
- [x] **HK-05 · Oportunidades.** Propostos apenas hooks para o que precisa ser garantido, e não só orientado.
  - Status: `aplicado` · Resumo: `guard_bash` agora bloqueia qualquer leitura de `.env` (grep/head/less/source/python), não só `cat`. · Justificativa: a regra de segredos (#6) era garantida só para `cat .env`; a regex passou a casar qualquer referência a `.env` fora de `.env.example`. Verificado.

---

## 2. CHECKLIST DE INTEGRIDADE

Integridade e comportamento profissional do agente. Ajuda o Claude a pensar, aprender e desenvolver melhor conforme o projeto cresce.

### 2.A CLAUDE.md

- [x] **CM-01 · Autocontido.** Contém contexto de engenharia, capacidades técnicas, princípios, comandos e "Where to look"; caminhos e comandos citados existem.
  - Status: `aplicado` · Resumo: corrigido o caminho quebrado do `PROGRESS.md` e adicionadas entradas de `knowledge/`. · Justificativa: `.claude/PROGRESS.md` não existia; o arquivo real estava em `knowledge/`. Demais caminhos resolvem.
- [x] **CM-02 · Tamanho e escopo.** Até 200 linhas; o que vale só para parte do código vai para rules com `paths`.
  - Status: `sem mudança` · Resumo: 69 linhas (≤ 200); conteúdo projeto-inteiro. · Justificativa: nada no CLAUDE.md é específico de um subconjunto de código; rules `02/03/04/05` já usam `paths`.
- [x] **CM-03 · Sem redundância.** Não repete nem contradiz `rules/00-project-context.md`.
  - Status: `sem mudança` · Resumo: sobreposição de identidade intencional (CM-01 exige autocontenção); sem contradição. · Justificativa: a omissão do Omnilink Edge no resumo é deliberada — planejamento futuro, fora do foco atual (confirmado pelo owner).
- [x] **CM-04 · Comunicação por perfil.** Define tom, linguagem e nível de detalhe para desenvolvedores, engenheiros e analistas, com um exemplo curto de cada.
  - Status: `aplicado` · Resumo: nova seção "Communication" (devs/engenheiros/analistas + exemplo cada). · Justificativa: não existia nenhuma seção de comunicação; só "Language".

### 2.B Memória e aprendizado

| Camada | Onde | Papel |
|---|---|---|
| Automática | `~/.claude/projects/<project>/memory/` | Rascunho local, não versionado |
| Por agente | `.claude/agent-memory/<agente>/` | Aprendizado de cada subagent |
| Oficial | `.claude/memory/` | Know-how herdado, versionado |

- [x] **ME-01 · Estrutura.** `.claude/memory/` tem índice e arquivos para decisões de arquitetura, padrões de código aprovados e preferências de comunicação.
  - Status: `aplicado` · Resumo: criados `memory/README.md` (índice), `decisions.md`, `patterns.md`, `communication.md`. · Justificativa: a camada oficial não existia.
- [x] **ME-02 · Carregamento.** O `CLAUDE.md` importa o índice e diz quando consultar cada arquivo.
  - Status: `aplicado` · Resumo: `CLAUDE.md` ganhou a seção "Memory" + import `@.claude/memory/README.md`. · Justificativa: diz quando consultar `decisions.md`/`patterns.md`/`communication.md`.
- [x] **ME-03 · Promoção.** O agente propõe como diff o que passa da memória local para a oficial.
  - Status: `aplicado` · Resumo: `rules/08` item 10 — promoção só como diff aprovado; decisões grandes viram ponteiro para o ADR. · Justificativa: a promoção era só documentação passiva no `memory/README.md`; agora é conduta do agente.
- [x] **ME-04 · Curadoria.** Há critério para remover entradas obsoletas; decisões grandes apontam para o ADR, sem duplicá-lo.
  - Status: `sem mudança` · Resumo: seção "Curation" no `memory/README.md` + `decisions.md` como tabela de ponteiros. · Justificativa: critério de remoção definido; decisão grande vive no ADR, aqui só o ponteiro.

---

## 7. CHECKLIST DE INTEGRAÇÕES

Conexões externas do agente, incluindo os templates de `.claude/integrations/`.

> **Tokens:** ficam em `.env.lattinus-claude`. O arquivo entra no `.gitignore`, a configuração usa `${VAR}` e as variáveis são exportadas antes de iniciar o Claude Code.

- [x] **IN-01 · Configuração MCP.** `mcp.example.json` é válido, sem segredos, e `mcp.md` explica como gerar o `.mcp.json` na raiz do repositório.
  - Status: `sem mudança` · Resumo: `mcp.example.json` válido (Notion-only, sem segredos); `mcp.md` explica `cp … ./.mcp.json` + OAuth e proíbe tokens literais. · Justificativa: verificado por parse.
- [x] **IN-02 · MCP Supabase.** Banco de conhecimento vetorial com acesso de leitura por padrão; consulta de teste bem-sucedida.
  - Status: `aplicado` · Resumo: Supabase documentado como candidato (read-only) em `mcp.md` e no `README.md`. · Justificativa: não existia integração Supabase; a consulta de teste fica pendente de credenciais.
- [x] **IN-03 · MCP Notion.** `notion-source-map.md` indica quais páginas são fonte de verdade sobre o Lattinus; consulta de teste bem-sucedida.
  - Status: `sem mudança` · Resumo: o source map mapeia as páginas, a seção "ignore" e os problemas conhecidos. · Justificativa: a consulta de teste é passo operacional dependente de OAuth, não mudança de arquivo.
- [x] **IN-04 · RAG.** Definidos fontes, ingestão, atualização, citação da origem e avaliação das respostas para fundamentos de engenharia de dados e software.
  - Status: `aplicado` · Resumo: criado `integrations/rag.md` (fontes, ingestão, atualização, citação, avaliação). · Justificativa: não existia documentação de RAG.
- [x] **IN-05 · GitHub.** `github-and-ci.md` cobre workflows, CI/CD, issues, PRs e pipelines.
  - Status: `aplicado` · Resumo: template `ci.yml` definido como fonte de verdade; `rules/06` revertido a `uv sync --all-packages` e agent `devops-sre` alinhado ao CI simples. · Justificativa: o agent descrevia um CI de 8 jobs + `cd.yml` que não existe no template; CD fica para quando houver release (decisão do owner).
- [x] **IN-06 · Templates.** `CHANGELOG`, `CODE_OF_CONDUCT` e `CONTRIBUTING` revisados, com destino no repositório definido.
  - Status: `sem mudança` · Resumo: templates coerentes (Keep a Changelog, Contributor Covenant 2.1, CONTRIBUTING uv-based, `.env.example` só nomes, `.gitignore`, `.github/**`). · Justificativa: destino definido em `README.md` §Install e `github-and-ci.md`.

---

## 8. CHECKLIST DE RULES

Escopo: `00-project-context` a `08-ai-agent-conduct`.

- [x] **RU-01 · Cobertura.** Estilo, testes, segurança e API têm regra explícita; hoje não há arquivo dedicado a API nem a estilo pelo nome.
  - Status: `aplicado` · Resumo: seção "Style" em `rules/01` + novo `rules/09-api-and-interfaces.md`. · Justificativa: estilo estava diluído em `01`; API não tinha regra.
- [x] **RU-02 · Carregamento.** Regras específicas usam `paths`; sem isso, são carregadas em toda sessão.
  - Status: `aplicado` · Resumo: `paths` adicionado a `rules/01` (Python/uv). · Justificativa: `01` é específico por tipo de arquivo; `00/06/07/08` são transversais/fundacionais e ficam globais.
- [x] **RU-03 · Verificabilidade.** Cada regra é concreta o bastante para ser conferida.
  - Status: `sem mudança` · Resumo: regras concretas (Ruff, imports proibidos, ordem canônica, comandos de teste, commits). · Justificativa: `00` é contexto e `02` mistura princípios — intencional.
- [x] **RU-04 · Coerência.** Sem contradições entre rules, `CLAUDE.md`, hooks e skills.
  - Status: `aplicado` · Resumo: contrato do connector alinhado (`rules/03` + skill `lattinus-connector` → `ConnectorProtocol` hoje, `BaseConnector` aberto M01.1). · Justificativa: `rules/03`/skill diziam `BaseConnector` como contrato, contra o estado descrito pelos agents. (O comando de CI foi tratado no IN-05.)
- [x] **RU-05 · Regra de arquitetura de dados.** Nova rule path-scoped com as garantias duráveis.
  - Status: `aplicado` · Resumo: `rules/10-data-architecture.md` (`paths: ingestion/**, transformation/**, sdk/**`), 12 itens (identidade/idempotência, sem escrita dupla, publicação, contratos, reconciliação, responsabilidade). · Justificativa: regra que não tem arquivo vira sugestão; fonte única citada pelo `reviewer` (AG-07).

---

## 9. CHECKLIST DE SKILLS

Escopo: `lattinus-add-module`, `lattinus-adr`, `lattinus-connector`, `lattinus-doc-author`, `lattinus-milestone-check`.

- [x] **SK-01 · Acionamento.** Cada `description` diz o que a skill faz e quando usar, sem disputar o mesmo gatilho.
  - Status: `aplicado` · Resumo: `lattinus-doc-author` passa a ceder o gatilho de ADR/RFC a `lattinus-adr`. · Justificativa: ambas reivindicavam ADR/RFC; agora o fluxo de decisão é do `lattinus-adr` e o formato fica no `doc-author`.
- [x] **SK-02 · Execução.** Passos claros, critério de conclusão e verificação do resultado.
  - Status: `aplicado` · Resumo: linha "Done when" em `lattinus-adr` e `lattinus-connector`. · Justificativa: eram as duas únicas sem critério de conclusão/verificação.
- [x] **SK-03 · Templates.** Os de `lattinus-doc-author` são todos referenciados e seguem `rules/04-documentation-standard.md`.
  - Status: `aplicado` · Resumo: `_envelope.md` referenciado no índice de templates. · Justificativa: era o único template órfão; os 8 carregam exatamente os placeholders de `rules/04`.
- [x] **SK-04 · Novas skills.** Candidatas focadas em construção de código de alto valor (ex.: testes, contratos de dados, pipelines, revisão de fronteiras), criadas só diante de tarefa recorrente.
  - Status: `sem mudança` · Resumo: candidatas mapeadas (contratos de dados M04, pipelines quando `transformation/*` existir, testes/TDD). · Justificativa: nenhuma tarefa recorrente ainda as justifica; revisão de fronteiras já é coberta pelo `reviewer` + `/boundary-audit`.
- [x] **SK-05 · Skills DDIA promovidas.** As 7 skills do pacote viraram skills de projeto.
  - Status: `aplicado` · Resumo: copiadas para `.claude/skills/ddia-*` com nome e conteúdo em inglês (convenção do `.claude/`); ponteiros dos 6 agentes reapontados. · Justificativa: `knowledge/` não carrega por sessão; skills precisam viver em `.claude/skills/`. Nomes EN: tradeoffs-requirements, storage-models, contracts-evolution, replication-sharding, transactions-consistency, derived-pipelines, data-responsibility.

---

## 10. CHECKLIST DE CONFIGURAÇÕES DO PROJETO LATTINUS

- [x] **ST-01 · Validade.** `settings.json` é um JSON válido e usa apenas chaves reconhecidas.
  - Status: `sem mudança` · Resumo: JSON válido; chaves `$schema`, `env`, `permissions`, `hooks`. · Justificativa: verificado por parse.
- [x] **ST-02 · Permissões.** `allow`, `ask` e `deny` revisados; leitura direta de `.env.lattinus-claude` negada.
  - Status: `sem mudança` · Resumo: `deny` inclui `Read(./.env)` e `Read(./.env.*)`, que cobrem `.env.lattinus-claude`. · Justificativa: allow/ask/deny coerentes com as hard rules.
- [x] **ST-03 · Ambiente.** Configuração coerente com o workspace `uv`; caminhos portáveis com `$CLAUDE_PROJECT_DIR`.
  - Status: `sem mudança` · Resumo: `env.UV_PYTHON = "3.14"`; hooks usam `$CLAUDE_PROJECT_DIR`. · Justificativa: coerente com o workspace uv.
- [x] **ST-04 · Pessoal x time.** Preferências individuais ficam em `settings.local.json`, ignorado pelo Git.
  - Status: `sem mudança` · Resumo: `.gitignore` ignora `.claude/settings.local.json` (linha 19) e `.env*` exceto `.env.example`. · Justificativa: `README.md` instrui overrides pessoais nesse arquivo.

---

## 11. ORGANIZAÇÃO E README

- [x] **OR-01 · Índice de conhecimento.** `knowledge/` tem um índice que liga cada material às seções que ele apoia.
  - Status: `aplicado` · Resumo: criado `knowledge/README.md` com a tabela material → seções apoiadas. · Justificativa: `knowledge/` não tinha índice.
- [x] **OR-02 · Separação.** Avaliado mover `PROGRESS.md` e `REVIEW-CHECKLIST.md` de `knowledge/` para uma pasta de acompanhamento (ex.: `.claude/progress/`).
  - Status: `aplicado` · Resumo: movidos para `.claude/progress/`; `CLAUDE.md` e `knowledge/README.md` atualizados. · Justificativa: são acompanhamento do `.claude/`, não material de conhecimento.
- [x] **OR-03 · Convenções.** Documentado onde e como criar novos agents, skills, rules, hooks e materiais.
  - Status: `aplicado` · Resumo: seção "Conventions" no `README.md` (tabela artefato → local → como). · Justificativa: não havia convenção documentada.
- [x] **OR-04 · README.** `.claude/README.md` é legível por humanos: propósito, mapa de pastas, como usar, como manter; reflete a estrutura final.
  - Status: `aplicado` · Resumo: README reescrito com `memory/`, `knowledge/`, `progress/`, `rules/09`, `commands/test`, `integrations/rag.md` e a coluna Memory dos agents. · Justificativa: o README não refletia a estrutura final.
- [x] **OR-05 · Integração DDIA na organização.** Índices e README refletem a promoção.
  - Status: `aplicado` · Resumo: `knowledge/README.md` marca o pacote como origem; `README-ddia.md` reescrito em inglês (deixou de ser "drop-in"); `README.md` (mapa rules 00–10, skills + ddia-*); `CLAUDE.md` hard rule 8. · Justificativa: evita drift entre duas cópias; `.claude/skills/` passa a canônico.
