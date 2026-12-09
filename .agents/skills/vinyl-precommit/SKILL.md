---
name: vinyl-precommit
description: Executa e valida os hooks locais bidirecionais de pre-commit e commitlint.
---

# Skill: Pre-commit & Commitlint — Amazon BR Vinyl Scraper

Habilidade especializada para executar, auditar e diagnosticar os portoes locais de qualidade, seguranca, arquitetura AST, cobertura de testes e validacao de mensagens de commit em **PT-BR** no repositorio **Amazon BR Vinyl Scraper**. Opera em paridade bidirecional 1:1 com o pipeline `.github/workflows/ci.yml` por meio do orquestrador `scripts/operations/clean_workspace.py`, da configuracao `linters/pre-commit-config.yaml`, dos alvos do `Makefile` e das regras de Conventional Commits definidas em `linters/commitlint.config.mjs`, em conformidade com `AGENTS.md`, `docs/engineering-standards.md`, `docs/engineering-ci-release.md` e `docs/agent-coverage.md`.

---

## 1. Quando Acionar Esta Habilidade

Acione `vinyl-precommit` sempre que precisar executar ou validar qualquer um dos cenarios abaixo:

- **Pre-Check Antes de Qualquer Commit:** Validar codigo Python, tipagem estrita (`mypy --strict`), fronteiras DDD/Clean via AST, seguranca (`Bandit`, `pip-audit`, `Gitleaks`), docstrings em PT-BR (`interrogate >= 100%`), **100% de cobertura branch** e empacotamento antes de registrar um commit.
- **Diagnostico de Bloqueio em Hook Local ou CI:** Identificar a causa raiz quando `pre-commit run` ou algum job de `.github/workflows/ci.yml` falhar em estagios de `lint`, `validate`, `security`, `test`, `build` ou `commitlint`.
- **Validacao de Mensagem de Commit (`commitlint`):** Conferir conformidade com o formato `tipo(escopo): assunto descritivo em PT-BR`, bloqueio de verbos em ingles e uso exclusivo de tipos e escopos homologados em `linters/commitlint.config.mjs`.
- **Configuracao de Ganchos Git no Ambiente Local (WSL):** Instalar ou restaurar os hooks `pre-commit` e `commit-msg` apontando para `linters/pre-commit-config.yaml`.

---

## 2. Hard Gates Inviolaveis

| Gate | Regra Estrita | Mecanismo de Verificacao |
| :--- | :--- | :--- |
| **Execucao Integral dos 5 Estagios Python** | Aprovar sequencialmente `lint`, `validate`, `security`, `test --coverage-fail-under 100` e `build` via `scripts/operations/clean_workspace.py`. | `clean_workspace.py` / `Makefile` |
| **Cobertura Branch 100%** | O estagio `test` exige estritamente `--coverage-fail-under 100` (statements e branches) e docstrings em PT-BR (`interrogate >= 100%`). | `clean_workspace.py --stage test` |
| **Pureza AST e Teto de 300 Linhas** | Zero imports proibidos entre camadas (`domain/`, `application/`) e maximo de **300 linhas** por arquivo em `src/vinyl_scraper/**/*.py`. | `clean_workspace.py --stage validate` / `lint` |
| **Paridade Bidirecional Local <-> CI** | `linters/pre-commit-config.yaml` e `.github/workflows/ci.yml` executam exatamente os mesmos comandos e thresholds. | `pre-commit` + CI |
| **Contrato `commitlint` em PT-BR** | Cabecalho `tipo(escopo): assunto descritivo em PT-BR` usando tipos e escopos validos em `linters/commitlint.config.mjs`, sem verbos em ingles no assunto. | Hook `commit-msg` (`commitlint`) |
| **Proibicao de `--no-verify` e Segredos** | Nunca usar `git commit --no-verify` nem incluir `.env`, bancos `*.db`/`*.sqlite` ou relatorios de `output/` no staging. | Hooks Git + `Gitleaks` |
| **Sobriedade Visual** | Zero emojis em mensagens de commit, docstrings, logs, scripts ou configuracoes. | `commitlint` + revisao estatica |

---

## 3. Procedimento Operacional de Validacao Pre-Commit e Commitlint (Playbook)

### Etapa 1: Execucao Sequencial dos Estagios via `clean_workspace.py`
1. Execute os cinco estagios canonicos para a area Python no terminal WSL:
   ```bash
   python scripts/operations/clean_workspace.py --area python --stage lint
   python scripts/operations/clean_workspace.py --area python --stage validate
   python scripts/operations/clean_workspace.py --area python --stage security
   python scripts/operations/clean_workspace.py --area python --stage test --coverage-fail-under 100
   python scripts/operations/clean_workspace.py --area python --stage build
   ```
2. Quando a alteracao envolver tambem arquivos de configuracao, scripts, workflows ou documentacao, valide todas as areas em lote:
   ```bash
   python scripts/operations/clean_workspace.py --area all --stage lint
   python scripts/operations/clean_workspace.py --area all --stage validate
   python scripts/operations/clean_workspace.py --area all --stage security
   python scripts/operations/clean_workspace.py --area all --stage test --coverage-fail-under 100
   python scripts/operations/clean_workspace.py --area all --stage build
   ```

### Etapa 2: Execucao dos Hooks `pre-commit` e Alvos Equivalentes do `Makefile`
1. Dispare a suite completa configurada em `linters/pre-commit-config.yaml` sobre os arquivos do repositorio:
   ```bash
   pre-commit run --config linters/pre-commit-config.yaml --all-files
   ```
2. Como alternativa equivalente via `Makefile`, utilize:
   ```bash
   make app-lint && make app-validate && make app-security && make app-test && make app-build
   ```

### Etapa 3: Validacao da Mensagem de Commit (`linters/commitlint.config.mjs`)
1. Formule o cabecalho respeitando o padrao `tipo(escopo): assunto descritivo em PT-BR`:
   - **Tipos permitidos:** `build`, `chore`, `ci`, `docs`, `feat`, `fix`, `perf`, `qa`, `refactor`, `revert`, `style`, `test`.
   - **Escopos permitidos:** `all`, `app`, `cli`, `config`, `deps`, `domain`, `infra`, `linters`, `parser`, `repo`, `scraper`, `test`.
2. Garanta que o assunto inicie com verbo de acao em portugues (ex.: `adicionar`, `corrigir`, `refatorar`, `atualizar`, `validar`) e nao contenha verbos em ingles (`add`, `fix`, `update`, `remove`, `implement`, `test`, `clean`, `change`).
3. Teste a mensagem diretamente contra o `commitlint` antes de efetivar o commit:
   ```bash
   echo "feat(scraper): adicionar parser de edicoes importadas" | npx --no-install commitlint --config linters/commitlint.config.mjs
   ```

### Etapa 4: Higienizacao e Instalacao dos Ganchos Locais
1. Remova caches e residuos temporarios antes de concluir:
   ```bash
   python scripts/operations/clean_workspace.py --area all --stage clean
   ```
2. Caso os ganchos ainda nao estejam instalados em `.git/hooks/`, registre ambos no ambiente local:
   ```bash
   pre-commit install --config linters/pre-commit-config.yaml --hook-type pre-commit --hook-type commit-msg
   ```

---

## 4. Matriz de Mapeamento de Estagios e Diagnostico de Falhas

| Comando / Estagio | Verificacoes Executadas | Causa Comum de Falha | Acao Corretiva Imediata |
| :--- | :--- | :--- | :--- |
| `--stage lint` | Formatacao Ruff, regras de estilo, `vulture` (codigo morto) e teto de **300 linhas**. | Import/funcao sem uso ou arquivo `.py` acima de 300 linhas. | Remover codigo morto e decompor modulo longo em unidades coesas. |
| `--stage validate` | `mypy --strict` e verificacao AST de fronteiras DDD/Clean. | Tipo ausente/`Any` indevido ou import externo em `domain/`/`application/`. | Completar anotacoes de tipo e mover integracao para `domain/ports.py` + `infrastructure/`. |
| `--stage security` | `Bandit`, `pip-audit` e `Gitleaks`. | Padrao inseguro, CVE em dependencia ou credencial/arquivo `.env` rastreado. | Corrigir vulnerabilidade, atualizar pacote e remover segredos do staging. |
| `--stage test --coverage-fail-under 100` | `pytest` offline com **100% branch** e `interrogate >= 100%`. | Branch condicional sem teste ou docstring ausente/em ingles. | Adicionar caso de teste offline e escrever docstring em **PT-BR**. |
| `--stage build` | Empacotamento e integridade estrutural do pacote Python. | Metadados invalidos ou erro de importacao no empacotamento. | Corrigir configuracao de build e validar imports. |
| Hook `commit-msg` (`commitlint`) | Gramatica `tipo(escopo): assunto`, enum de tipos/escopos e bloqueio de ingles. | Verbo em ingles no assunto, escopo fora do enum ou linha longa no corpo. | Reescrever mensagem em **PT-BR** usando escopo homologado em `linters/commitlint.config.mjs`. |

---

## 5. Fontes Canonicas

- `AGENTS.md`
- `docs/engineering-standards.md`
- `docs/engineering-ci-release.md`
- `docs/agent-coverage.md`
- `linters/pre-commit-config.yaml`
- `linters/commitlint.config.mjs`
- `scripts/operations/clean_workspace.py`
- `Makefile`
- `.github/workflows/ci.yml`