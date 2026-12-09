---
name: vinyl-ci-release
description: Mantem a paridade bidirecional entre pre-commit, Makefile, GitHub Actions e Semantic Release.
---

# Skill: CI/CD & Semantic Release — Amazon BR Vinyl Scraper

Habilidade especializada para configurar, auditar e manter a paridade bidirecional 1:1 entre a esteira local (`linters/pre-commit-config.yaml` e `Makefile`), o orquestrador central (`scripts/operations/clean_workspace.py`), o pipeline remoto do GitHub Actions (`.github/workflows/ci.yml`) e o fluxo automatizado de versionamento e changelog via Semantic Release (`linters/releaserc.json` e `docs/CHANGELOG.md`) no repositorio **Amazon BR Vinyl Scraper**. Opera em conformidade estrita com `AGENTS.md`, `docs/engineering-ci-release.md`, `docs/engineering-standards.md` e `docs/agent-coverage.md`.

---

## 1. Quando Acionar Esta Habilidade

Acione `vinyl-ci-release` sempre que realizar qualquer uma das atividades abaixo:

- **Alteracao ou Adicao de Quality Gates:** Modificar estagios, argumentos, linters ou thresholds em `scripts/operations/clean_workspace.py`, `Makefile`, `linters/pre-commit-config.yaml` ou `.github/workflows/ci.yml`.
- **Evolucao de Regras de Commit (`linters/commitlint.config.mjs`):** Atualizar tipos, escopos permitidos ou regras de bloqueio de verbos em ingles para Conventional Commits em **PT-BR**.
- **Configuracao de Semantic Release e Changelog:** Ajustar regras de incremento SemVer, plugins de notas de versao ou caminhos de saida em `linters/releaserc.json` e `docs/CHANGELOG.md`.
- **Auditoria de Paridade Local vs. Remoto:** Diagnosticar divergencias entre falhas detectadas localmente no `pre-commit` e jobs executados no GitHub Actions.

---

## 2. Hard Gates Inviolaveis

| Gate | Regra Estrita | Mecanismo de Verificacao |
| :--- | :--- | :--- |
| **Paridade 1:1 de Gates** | `.github/workflows/ci.yml`, `linters/pre-commit-config.yaml` e `Makefile` executam exatamente os mesmos comandos e thresholds via `scripts/operations/clean_workspace.py`. | Revisao de diff + `pre-commit` |
| **Contrato `commitlint` em PT-BR** | Mensagens de commit obedecem ao formato `tipo(escopo): assunto descritivo em PT-BR` com tipos e escopos homologados em `linters/commitlint.config.mjs` e zero verbos em ingles no assunto. | Gancho `commit-msg` + CI |
| **Sincronizacao `linters/releaserc.json`** | `linters/releaserc.json` permanece alinhado aos tipos do `commitlint` e gera automaticamente `docs/CHANGELOG.md` sem edicoes manuais divergentes. | Validacao JSON + `docs/engineering-ci-release.md` |
| **Integridade dos Scanners e Cobertura** | Manter ativos e sem rebaixamento: AST boundaries, `mypy --strict`, `interrogate >= 100%`, teto de **300 linhas**, **100% de cobertura branch**, `Bandit`, `pip-audit` e `Gitleaks`. | `make app-lint` / `validate` / `security` / `test` |
| **Proibicao de `--no-verify` e Segredos** | Nunca usar `git commit --no-verify` nem versionar `.env`, bancos `*.db`/`*.sqlite` ou relatorios em `output/`. | `.gitignore` + `Gitleaks` + hooks Git |
| **Sobriedade Visual** | Proibido inserir emojis em workflows, configuracoes de release, `docs/CHANGELOG.md`, logs ou mensagens de commit. | Revisao estatica + `commitlint` |

---

## 3. Procedimento Operacional de CI/CD e Semantic Release (Playbook)

### Etapa 1: Sincronizacao Bidirecional dos Gates
1. Sempre que alterar qualquer regra de verificacao, inspecione e atualize em conjunto os quatro arquivos da esteira:
   - `scripts/operations/clean_workspace.py` (definicao dos estagios `lint`, `validate`, `security`, `test`, `build`, `clean`)
   - `Makefile` (alvos `app-lint`, `app-validate`, `app-security`, `app-test`, `app-build`, `app-clean`)
   - `linters/pre-commit-config.yaml` (hooks locais disparados antes do commit)
   - `.github/workflows/ci.yml` (jobs remotos executados em push e pull request)
2. Confirme que ambos os ambientes acionam `scripts/operations/clean_workspace.py` com parametros identicos (incluindo `--coverage-fail-under 100` no estagio `test`).

### Etapa 2: Auditoria de Commitlint e Semantic Release
1. Verifique se os tipos autorizados em `linters/commitlint.config.mjs` (`build`, `chore`, `ci`, `docs`, `feat`, `fix`, `perf`, `qa`, `refactor`, `revert`, `style`, `test`) e os escopos (`all`, `app`, `cli`, `config`, `deps`, `domain`, `infra`, `linters`, `parser`, `repo`, `scraper`, `test`) estao coerentes com as regras de analise de commits em `linters/releaserc.json`.
2. Confirme que `linters/releaserc.json` aponta explicitamente para `docs/CHANGELOG.md` na atualizacao automatizada de historico e na publicacao de releases SemVer (`feat` -> `minor`, `fix`/`perf` -> `patch`, `BREAKING CHANGE` -> `major`).
3. Valide a sintaxe JSON de `linters/releaserc.json` e a integridade de `docs/CHANGELOG.md`.

### Etapa 3: Validacao Local em Paridade com o GitHub Actions
1. Execute toda a bateria de portoes no terminal WSL antes de registrar o commit:
   ```bash
   make app-lint
   make app-validate
   make app-security
   make app-test
   make app-build
   pre-commit run --config linters/pre-commit-config.yaml --all-files
   make app-clean
   ```
2. Verifique se os ganchos locais do Git estao ativos (`pre-commit install --config linters/pre-commit-config.yaml --hook-type pre-commit --hook-type commit-msg`).

### Etapa 4: Fechamento e Registro em PT-BR
1. Atualize `docs/engineering-ci-release.md`, `docs/agent-coverage.md` e `AGENTS.md` caso algum estagio, escopo ou regra de release tenha sido modificado (`vinyl-surface-sync`).
2. Finalize com Conventional Commit em **PT-BR** validado pelo `commitlint` (por exemplo: `ci(linters): alinhar estagios de validacao entre pre-commit e github actions`).

---

## 4. Matriz de Verificacao de Paridade

| Ponto de Controle | Arquivo de Referencia | Condicao de Aprovacao |
| :--- | :--- | :--- |
| **Orquestracao de Estagios** | `scripts/operations/clean_workspace.py` | Todos os estagios (`lint`, `validate`, `security`, `test`, `build`, `clean`) deterministicos. |
| **Ganchos Locais** | `linters/pre-commit-config.yaml` | Executa os mesmos comandos do CI e bloqueia commits fora do padrao. |
| **Pipeline Remoto** | `.github/workflows/ci.yml` | Espelha 1:1 o `Makefile` e o `pre-commit`, acionando Semantic Release na branch principal. |
| **Automacao de Release** | `linters/releaserc.json` + `docs/CHANGELOG.md` | JSON valido, mapeamento SemVer integro e `docs/CHANGELOG.md` sincronizado sem edicao manual avulsa. |

---

## 5. Fontes Canonicas

- `AGENTS.md`
- `docs/engineering-ci-release.md`
- `docs/engineering-standards.md`
- `docs/agent-coverage.md`
- `linters/pre-commit-config.yaml`
- `linters/commitlint.config.mjs`
- `linters/releaserc.json`
- `.github/workflows/ci.yml`