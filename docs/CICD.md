# Guia de Orientação — CI/CD da Data Ingestion (Lattinus)

Este guia instrui **como usar**, **o que fazer** e **como configurar** a automação de
integração e entrega contínua da seção **Data Ingestion**. Os workflows estão em inglês
(jobs, steps e comentários) para padronização; a documentação permanece em PT-BR.

Índice:
1. Arquivos e papéis
2. Pré-requisitos
3. Uso no dia a dia (fluxo de trabalho)
4. Configuração inicial no GitHub (passo a passo)
5. Referência dos jobs (o que faz · quando falha · como corrigir)
6. Como ativar os gates que ainda estão dormentes
7. Como estender (novo provider/adapter · testes de contrato)
8. Rodar os mesmos comandos localmente
9. Rastreabilidade aos documentos Lattinus
10. Perguntas frequentes

---

## 1. Arquivos e papéis

| Arquivo | Papel |
|---|---|
| `.github/workflows/ci.yml` | Integração contínua: guards, lint, testes, contratos, segurança, build. Roda em PR e push. |
| `.github/workflows/cd.yml` | Entrega/liberação: build do release, publicação de artefatos, imagem OCI e deploy. Roda em tag/release. |
| `docs/CICD.md` | Este guia (uso e configuração). |

Regra simples: **CI valida todo commit/PR**; **CD só publica/entrega** a partir de uma tag
`vX.Y.Z` ou de um Release publicado.

---

## 2. Pré-requisitos

- Repositório no GitHub (hoje: `Gabrieln18/lattinus`).
- Branch padrão atual: **`master`** (recomenda-se renomear para `main` — ver §4.2).
- GitHub Actions habilitado (padrão em repositórios públicos e na maioria dos privados).
- Sem segredos obrigatórios para o CI. O CD usa `GITHUB_TOKEN` (automático) e, no deploy,
  segredos do Prefect (opcionais até o alvo existir).

---

## 3. Uso no dia a dia (fluxo de trabalho)

```text
feature branch ──push──▶ PR (para main/develop) ──▶ CI roda e precisa ficar VERDE
                                                     │
                                                     ▼
                                          merge (squash) em main/develop
                                                     │
                                                     ▼
                                          (quando for lançar versão)
                                          tag vX.Y.Z OU Release publicado
                                                     │
                                                     ▼
                                          CD: build → release → imagem → deploy
```

O que você faz na prática:
1. Abra uma branch: `git switch -c feat/sentinel2-adapter`.
2. Faça commits e dê push; abra o PR.
3. Espere o check **"CI (required)"** ficar verde (é o gate único — ver §4.3).
4. Se falhar, veja §5 para mapear o job que falhou e o comando local de reprodução.
5. Depois do merge, para lançar: crie a tag `git tag v0.2.0 && git push origin v0.2.0`.

Disparo manual: em **Actions → CI → Run workflow** (ou **CD → Run workflow**).

---

## 4. Configuração inicial no GitHub (passo a passo)

### 4.1 Permissões do workflow
- **Settings → Actions → General → Workflow permissions**: mantenha **read** como padrão;
  conceda escrita apenas onde necessário.
- Marque **"Allow GitHub Actions to create and approve pull requests"** se quiser automações de PR.
- O `ci.yml` já declara `permissions: contents: read` no topo (menor privilégio) e
  `security-events: write` apenas no job de SAST. O `cd.yml` pede `contents: write`
  (anexar artefatos ao Release) e `packages: write` (imagem no GHCR) somente nos jobs que precisam.

### 4.2 Branch padrão
- **Settings → Branches → Default branch → Renomear `master` → `main`** (recomendado).
- Os triggers já cobrem `main` **e** `master`; depois de renomear, remova `master` dos dois
  workflows (`on.push.branches`, `on.pull_request.branches`).

### 4.3 Branch protection (torna o gate obrigatório)
- **Settings → Branches → Add rule** para `main` (e `develop`, se usar):
  - ✅ Require a pull request before merging.
  - ✅ Require status checks to pass → selecione **`CI (required)`**.
  - ✅ Require branches to be up to date before merging (recomendado).
- O job `CI (required)` falha se **qualquer** job bloqueante falhar, for cancelado ou pulado —
  é por isso que ele existe.

### 4.4 Environment de produção (para o deploy)
- **Settings → Environments → New environment → `production`**.
- Em **Deployment protection rules**, adicione **Required reviewers** (aprovação manual).
- O job `deploy` do `cd.yml` referencia `environment: production`, então só roda após aprovação.

### 4.5 Secrets e Variables
- **CI**: nenhum segredo é obrigatório. `GITHUB_TOKEN` é automático.
- **CD / deploy** (**Settings → Secrets and variables → Actions**), quando o alvo existir:
  - `PREFECT_API_URL` (secret) — endpoint do Prefect.
  - `PREFECT_API_KEY` (secret) — credencial do Prefect.
  - `PYPI_TOKEN` (secret) — só se publicar no PyPI (ver §6).
- O gitleaks usa `GITHUB_TOKEN`; para repositórios privados pode exigir licença própria —
  consulte a doc da action se aplicável.

### 4.6 Code scanning / CodeQL
- **Settings → Security → Code scanning**: os resultados do job `sast` aparecem aqui após rodar.
- O job está **não-bloqueante** (`continue-on-error: true`) enquanto a toolchain CodeQL
  acompanha o Python 3.14. Quando confirmar suporte ao 3.14, remova essa linha para torná-lo
  gate obrigatório.

### 4.7 Container registry (GHCR)
- O job `image` publica em `ghcr.io/<owner>/<repo>/ingestion`. Nenhuma configuração extra é
  necessária — o `GITHUB_TOKEN` tem `packages: write` no job.
- O job detecta a presença de um `Dockerfile` na raiz e **pula os passos de build** quando ele
  não existe (emite um `notice`). Enquanto não houver Dockerfile, o Release não quebra.

---

## 5. Referência dos jobs (o que faz · quando falha · como corrigir)

### CI (`ci.yml`)

| Job | O que faz | Comando local para reproduzir |
|---|---|---|
| `guards` | Verifica `uv.lock` em sincronia, bloqueia import direto de `boto3`/`botocore`/`minio` e restringe plugins de conector (`eodag`, `rio_cogeo`, `stac_validator`, `fsspec`, `adlfs`, `gcsfs`) a `connectors/` | `uv lock --check` |
| `lint` | `ruff check` + `ruff format --check` | `uv run ruff check . && uv run ruff format --check .` |
| `test` | Testes unit/integration com cobertura, matriz ubuntu/macOS/windows | `uv run --all-packages --all-extras pytest -q` |
| `contract` | Suíte `ingestion/tests/contract` (IF-001 §7) | `uv run --all-packages --all-extras pytest -q ingestion/tests/contract` |
| `security` | gitleaks (segredos) + pip-audit (vulnerabilidades) | `uvx pip-audit --requirement <(uv export --frozen --no-emit-project --format requirements-txt)` |
| `sast` | CodeQL Python (não-bloqueante hoje) | — (só no GitHub) |
| `build` | `uv build --all-packages` (wheel + sdist) | `uv build --all-packages` |
| `ci` | Gate agregador — status único para a branch protection | — |

Correções comuns:
- **`guards` falhou em lockfile**: rode `uv lock` e faça commit do `uv.lock`.
- **`guards` acusou boto3/minio**: remova o import direto; use o **Lattinus Storage SDK**
  (invariante STK-001 §4 / ARQ-001 §7).
- **`guards` acusou plugin de conector fora de `connectors/`**: `eodag` (e demais plugins
  opcionais) só podem ser importados por um adapter em `connectors/`. Mova o import para o
  adapter do provider (STK-001 §3.2/§5). O teste `tests/test_plugin_boundary.py` aplica a
  mesma regra localmente.
- **`test` falhou com `ModuleNotFoundError: No module named 'lattinus_ingestion'`**: sintoma
  clássico de esquecer `--all-packages` no uv workspace. Use sempre
  `uv sync --all-packages` / `uv run --all-packages`.
- **`test` falha só em windows/macOS**: provavelmente falta wheel de dependência de geodata
  (rasterio/pyproj/shapely) para Python 3.14 naquele SO. Reduza a matriz para `[ubuntu-latest]`
  e reative quando os wheels existirem.

### CD (`cd.yml`)

| Job | O que faz | Observação |
|---|---|---|
| `build` | Empacota wheel + sdist do release | Sempre roda em tag/release |
| `release` | Anexa os artefatos ao GitHub Release | Requer `contents: write` |
| `image` | Build + push da imagem OCI em `ghcr.io` | Só roda se houver `Dockerfile` na raiz |
| `deploy` | Rollout de deployments Prefect | Environment `production` + segredos Prefect |

---

## 6. Como ativar os gates que ainda estão dormentes

1. **Testes de contrato** (IF-001 §7): crie `ingestion/tests/contract/` com testes de
   idempotência/erros/compatibilidade do contrato `persist_bronze`/`get_asset`. O job `contract`
   passa a ser um gate real automaticamente (hoje ele só emite um `notice`).
2. **CodeQL bloqueante**: confirmado o suporte a Python 3.14, remova
   `continue-on-error: true` do job `sast`. Alternativa mais leve: trocar por Semgrep.
3. **Imagem OCI**: adicione um `Dockerfile` na raiz (build do workspace uv). O job `image`
   passa a executar e publicar no GHCR.
4. **Publicar pacote**: substitua o passo de Release por `uv publish` apontando para
   PyPI/GitHub Packages e forneça o token:
   ```yaml
   - run: uv publish --token "${{ secrets.PYPI_TOKEN }}"
   ```
5. **CD contínuo para staging**: adicione um `workflow_run` que dispara o `cd.yml` após o CI
   ficar verde em `main` (deploy automático sem tag).

---

## 7. Como estender (novo provider/adapter · testes de contrato)

- **Novo adapter** (ex.: `connectors/sentinel2`): siga o contrato `BaseConnector`
  (`authenticate`, `discover`, `download`, `map_metadata`, `health_check` — ARQ-001 §6) e
  adicione os testes em `ingestion/tests`. O job `test` cobre a suíte toda.
- **Smoke por adapter** (STK-001 §7): coloque um teste de fumaça por adapter; ele roda junto
  no job `test`.
- **Fronteira de storage**: nunca importe `boto3`/`minio` diretamente — o job `guards` reprova.
  Use o Storage SDK via IF-001.
- **Fronteira de plugin**: plugins de conector (ex.: `eodag`) são dependências **opcionais** do
  membro (`ingestion/pyproject.toml`, extra `connectors`) e só podem ser importados dentro de
  `connectors/`. O job `guards` reprova um import fora desse diretório. Instale as extras nos
  comandos locais com `--all-extras` (o CI já usa `uv sync --frozen --all-packages --all-groups
  --all-extras`).
- **Contrato**: mudanças de breaking incrementam major (IF-001 §7); a suíte `contract` é o
  lugar de verificar a compatibilidade.

---

## 8. Rodar os mesmos comandos localmente

```bash
uv sync --frozen --all-packages --all-groups --all-extras  # instala membros + plugins opcionais
uv lock --check                                       # guards
uv run ruff check . && uv run ruff format --check .   # lint
uv run --all-packages --all-extras pytest -q          # testes
uv build --all-packages                               # build do artefato
```

---

## 9. Rastreabilidade aos documentos Lattinus

| Gate | Fonte |
|---|---|
| lockfile + build reproduzível | STK-001 §7 |
| sem boto3/minio direto | STK-001 §4/§8 · ARQ-001 §7 |
| ruff / formatação | STK-001 §2 |
| matriz de SO (edge & cloud) | ARQ-001 §9 |
| testes de contrato | IF-001 §7 · EVT-001 |
| segredos e dependências | STK-001 §6 |

---

## 10. Perguntas frequentes

- **Preciso de segredos para o CI passar?** Não. Só o CD/deploy precisa, e apenas quando o
  alvo (Prefect/registry) existir.
- **Por que o check obrigatório se chama "CI (required)"?** É o gate agregador; configurá-lo
  como *required* evita ter que marcar cada job manualmente na branch protection.
- **O pipeline nasceu vermelho no `pytest`?** Falta `--all-packages` (membro do workspace não
  instalado). Veja §5.
- **Posso usar `main` em vez de `master`?** Sim — renomeie a branch (§4.2) e remova `master`
  dos triggers.
- **Onde vejo os resultados de segurança?** CodeQL em *Security → Code scanning*; gitleaks e
  pip-audit nos logs do job `security`.
