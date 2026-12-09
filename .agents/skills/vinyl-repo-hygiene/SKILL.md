---
name: vinyl-repo-hygiene
description: Limpa caches, artefatos temporarios e verifica arquivos orfaos.
---

# Skill: Repo Hygiene — Amazon BR Vinyl Scraper

Habilidade especializada para higienizacao deterministica do workspace, remocao de caches de execucao, identificacao de arquivos orfaos ou codigo morto e protecao contra vazamento de artefatos locais de runtime no repositorio **Amazon BR Vinyl Scraper**. Opera por meio do orquestrador `scripts/operations/clean_workspace.py` e do alvo `make app-clean`, mantendo o repositorio limpo antes de commits, builds e releases, em conformidade com `AGENTS.md`, `docs/structure.md`, `docs/engineering-standards.md` e `docs/agent-coverage.md`.

---

## 1. Quando Acionar Esta Habilidade

Acione `vinyl-repo-hygiene` sempre que executar qualquer uma das atividades abaixo:

- **Preparacao Antes de Commits ou Builds:** Expurgar diretorios de cache (`__pycache__`, `.pytest_cache`, `.mypy_cache`, `.ruff_cache`, `.coverage`, `htmlcov/`, `build/`, `dist/`, `*.egg-info`) antes de registrar commits ou validar empacotamento.
- **Auditoria de Arquivos Orfaos e Codigo Morto:** Detectar modulos, fixtures, scripts ou simbolos sem referencias no projeto (`vulture`) apos refatoracoes arquiteturais ou movimentacao de arquivos.
- **Segregacao de Artefatos Locais de Runtime:** Verificar que arquivos `.env`, bancos locais `*.db` / `*.sqlite` e relatorios gerados em `output/` nao estejam rastreados no Git nem misturados ao codigo-fonte.
- **Verificacao Estrutural de Modularidade:** Conferir se nenhum arquivo `.py` em `src/vinyl_scraper/` excede **300 linhas** ou permanece fora da topologia canonica documentada em `docs/structure.md`.

---

## 2. Hard Gates Inviolaveis

| Gate | Regra Estrita | Mecanismo de Verificacao |
| :--- | :--- | :--- |
| **Limpeza Deterministica (`clean_workspace.py`)** | Executar `python scripts/operations/clean_workspace.py --area python --stage clean` (ou `make app-clean`) antes de concluir builds e entregas. | `clean_workspace.py --stage clean` |
| **Isolamento de Runtime e Segredos** | Proibido versionar ou manter no staging arquivos `.env`, bancos `*.db`/`*.sqlite` ou relatorios em `output/`. | `.gitignore` + `Gitleaks` (`make app-security`) |
| **Ausencia de Codigo Morto (`vulture`)** | Nenhum import, variavel, metodo ou modulo orfao sem uso permanece em `src/vinyl_scraper/` ou `tests/`. | Vulture (`make app-lint`) |
| **Conformidade Topologica (`docs/structure.md`)** | Todos os arquivos permanecem nos diretorios canonicos (`src/vinyl_scraper/`, `tests/`, `scripts/`, `linters/`, `docs/`, `.agents/`). | Revisao estrutural + `vinyl-surface-sync` |
| **Teto de 300 Linhas e Docstrings PT-BR** | Arquivos em `src/vinyl_scraper/**/*.py` possuem no maximo **300 linhas**, docstrings em **PT-BR** (`interrogate >= 100%`) e **zero emojis**. | `make app-lint` + `make app-test` |

---

## 3. Procedimento Operacional de Higienizacao e Auditoria (Playbook)

### Etapa 1: Limpeza de Caches e Artefatos Temporarios
1. Execute o estagio de limpeza Python via orquestrador central no terminal WSL:
   ```bash
   python scripts/operations/clean_workspace.py --area python --stage clean
   ```
2. Quando houver alteracoes em multiplas areas do repositorio, execute a limpeza global ou o alvo equivalente do `Makefile`:
   ```bash
   python scripts/operations/clean_workspace.py --area all --stage clean
   make app-clean
   ```

### Etapa 2: Verificacao de Arquivos Orfaos e Codigo Morto
1. Acione o estagio de lint para rodar o **Vulture** e identificar imports, funcoes, classes ou variaveis nao utilizadas:
   ```bash
   python scripts/operations/clean_workspace.py --area python --stage lint
   ```
2. Inspecione a arvore de diretorios (`src/vinyl_scraper/`, `tests/`, `scripts/`, `docs/`) comparando-a com `docs/structure.md` para remover arquivos obsoletos, fixtures sem referencia ou scripts temporarios.
3. Confirme que nenhum arquivo Python em `src/vinyl_scraper/` ultrapassou o teto de **300 linhas**.

### Etapa 3: Auditoria de Staging e Segregacao de Runtime
1. Verifique o estado da arvore Git antes de preparar o commit:
   ```bash
   git status --ignored -s
   ```
2. Confirme que:
   - Arquivos `.env` permanecem estritamente locais e ignorados.
   - Bancos `*.db` e `*.sqlite` gerados por execucoes locais ou testes fora de `tmp_path` foram removidos e nao aparecem no staging.
   - Diretorios e arquivos em `output/` nao foram adicionados ao controle de versao.

### Etapa 4: Validacao Final Pre-Commit
1. Apos higienizar o workspace, execute os hooks locais configurados em `linters/pre-commit-config.yaml`:
   ```bash
   pre-commit run --config linters/pre-commit-config.yaml --all-files
   ```
2. Garanta que o workspace encerre limpo (`git status -sb`) antes de registrar o commit em **PT-BR**.

---

## 4. Matriz de Artefatos, Caches e Tratamento

| Categoria | Exemplos no Repositorio | Tratamento Obrigatorio |
| :--- | :--- | :--- |
| **Caches de Ferramentas Python** | `__pycache__/`, `.pytest_cache/`, `.mypy_cache/`, `.ruff_cache/`, `.coverage`, `htmlcov/` | Remover automaticamente via `clean_workspace.py --area python --stage clean`. |
| **Artefatos de Empacotamento** | `build/`, `dist/`, `*.egg-info/` | Expurgar apos validacao de `--stage build` via `--stage clean`. |
| **Dados Locais de Runtime** | `.env`, `*.db`, `*.sqlite`, `output/*` | Manter fora do Git (`.gitignore`); nunca adicionar ao staging nem versionar. |
| **Codigo Morto e Modulos Orfaos** | Funcoes/imports sem chamadores, fixtures obsoletas, arquivos fora de `docs/structure.md` | Detectar via `vulture` (`make app-lint`) e revisao estrutural; remover diretamente. |

---

## 5. Fontes Canonicas

- `AGENTS.md`
- `docs/structure.md`
- `docs/engineering-standards.md`
- `docs/agent-coverage.md`
- `scripts/operations/clean_workspace.py`
- `Makefile`
- `linters/pre-commit-config.yaml`