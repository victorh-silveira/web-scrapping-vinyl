---
name: vinyl-surface-sync
description: Garante sincronizacao entre codigo, testes, Makefile, docs/ e README.md.
---

# Skill: Surface Sync — Amazon BR Vinyl Scraper

Habilidade especializada para garantir a consistencia documental, estrutural e operacional entre o codigo-fonte (`src/vinyl_scraper/`), as suites de testes (`tests/`), os alvos do `Makefile`, o orquestrador (`scripts/operations/clean_workspace.py`), o harness `.agents/`, o manifesto `AGENTS.md`, o `README.md` e a documentacao tecnica em `docs/` no repositorio **Amazon BR Vinyl Scraper**. Opera como etapa obrigatoria de fechamento apos qualquer alteracao estrutural, impedindo divergencias entre a realidade executavel do sistema e suas fontes canonicas, em conformidade com `AGENTS.md`, `docs/structure.md`, `docs/arquitetura.md`, `docs/engineering-standards.md`, `docs/engineering-ci-release.md` e `docs/agent-coverage.md`.

---

## 1. Quando Acionar Esta Habilidade

Acione `vinyl-surface-sync` sempre que concluir qualquer uma das alteracoes abaixo:

- **Mudancas na Topologia de Diretorios ou Modulos:** Criar, renomear, mover ou remover pacotes e arquivos em `src/vinyl_scraper/`, `tests/`, `scripts/`, `linters/` ou `.agents/` (exige atualizacao em `docs/structure.md`).
- **Evolucao do Harness de IA (`.agents/` e `AGENTS.md`):** Adicionar ou alterar subagentes em `.agents/agents/`, regras em `.agents/rules/`, habilidades em `.agents/skills/` ou servidores em `.agents/mcp.json` (exige atualizacao em `docs/agent-coverage.md` e `AGENTS.md`).
- **Alteracoes de CLI, Fluxo Operacional ou Instalacao:** Modificar subcomandos, parametros (`vinyl-scraper analyze --input ...`), requisitos de ambiente WSL Linux, variaveis `.env` de exemplo ou dependencias (exige atualizacao em `README.md`).
- **Mudancas Arquiteturais ou de Quality Gates:** Criar novas portas em `domain/ports.py`, ajustar regras de dominio/Money, alterar alvos do `Makefile` ou modificar estagios de `scripts/operations/clean_workspace.py` (exige sincronizacao em `docs/arquitetura.md`, `docs/engineering-standards.md` e `docs/engineering-ci-release.md`).

---

## 2. Hard Gates Inviolaveis

| Gate | Regra Estrita | Mecanismo de Verificacao |
| :--- | :--- | :--- |
| **Atualizacao Estrutural (`docs/structure.md`)** | Toda criacao, remocao ou movimentacao de arquivos e pacotes e refletida na arvore documentada em `docs/structure.md`. | Revisao de diff + `vinyl-surface-sync` |
| **Rastreabilidade do Harness (`docs/agent-coverage.md`)** | Todo subagente, regra `.mdc`, habilidade `SKILL.md` e servidor MCP permanece mapeado em `docs/agent-coverage.md` e `AGENTS.md`. | Revisao de cobertura + `AGENTS.md` |
| **Fidelidade do `README.md`** | Comandos de instalacao, execucao CLI (`vinyl-scraper`), exemplos e requisitos refletem exatamente o comportamento atual do codigo. | Revisao tecnica + testes CLI |
| **Paridade de Gates (`Makefile` <-> `clean_workspace.py`)** | Alvos do `Makefile` (`app-lint`, `app-validate`, `app-security`, `app-test`, `app-build`, `app-clean`) espelham fielmente `scripts/operations/clean_workspace.py`, `linters/pre-commit-config.yaml` e `.github/workflows/ci.yml`. | `pre-commit` + CI |
| **Integridade de Testes e Cobertura 100%** | Alteracoes estruturais preservam testes unitarios/integracao offline e **100% de cobertura branch** (`--coverage-fail-under 100`). | `make app-test` |
| **Idioma PT-BR e Sobriedade Visual** | Toda documentacao atualizada (`README.md`, `docs/`, `AGENTS.md`) e redigida em **PT-BR** com **zero emojis** e links internos validos. | Revisao estatica + `pre-commit` |

---

## 3. Procedimento Operacional de Sincronizacao (Playbook)

### Etapa 1: Mapeamento do Raio de Impacto da Mudanca
1. Inspecione os arquivos modificados ou criados no workspace (`git status -sb` e `git diff --name-only`).
2. Identifique quais superficies acopladas foram impactadas pela mudanca estrutural:
   - Arvore de diretorios e responsabilidades -> `docs/structure.md`
   - Limites de camadas DDD/Clean e `domain/ports.py` -> `docs/arquitetura.md`
   - Subagentes, regras, skills, MCP ou invariantes -> `docs/agent-coverage.md` e `AGENTS.md`
   - Uso da aplicacao, CLI, configuracao e comandos -> `README.md`
   - Gates de qualidade, linters, pre-commit ou releases -> `docs/engineering-standards.md` e `docs/engineering-ci-release.md`

### Etapa 2: Atualizacao Sincronizada de `docs/structure.md`, `docs/agent-coverage.md` e `README.md`
1. **`docs/structure.md`:** Atualize diagramas de arvore, descricoes de modulos e responsabilidades de camada para refletir fielmente a estrutura real de `src/vinyl_scraper/`, `tests/`, `scripts/`, `linters/`, `docs/` e `.agents/`.
2. **`docs/agent-coverage.md` e `AGENTS.md`:** Registre novos componentes de `.agents/`, atualize tabelas de roteamento por tarefa e confirme que nenhum agente, regra ou skill ficou orfao sem cobertura documentada.
3. **`README.md`:** Revise exemplos de linha de comando, argumentos da CLI (`vinyl-scraper`), estrutura resumida e instrucoes de execucao dos testes e alvos `make` para eliminar comandos obsoletos.

### Etapa 3: Validacao de Links Internos e Coerencia entre Codigo, Testes e `Makefile`
1. Confirme que todos os caminhos relativos referenciados em `AGENTS.md`, `README.md` e `docs/*.md` apontam para arquivos existentes no repositorio.
2. Verifique que os alvos expostos no `Makefile` (`make help`, `app-lint`, `app-validate`, `app-security`, `app-test`, `app-build`, `app-clean`) correspondem aos estagios implementados em `scripts/operations/clean_workspace.py`.

### Etapa 4: Execucao dos Portoes e Fechamento
1. Rode a bateria completa de verificacao e limpeza antes de commitar:
   ```bash
   make app-lint
   make app-validate
   make app-security
   make app-test
   make app-build
   pre-commit run --config linters/pre-commit-config.yaml --all-files
   make app-clean
   ```
2. Registre o commit em **PT-BR** validado por `linters/commitlint.config.mjs` (por exemplo: `docs(repo): sincronizar structure.md, agent-coverage.md e README.md`).

---

## 4. Matriz de Impacto e Superficies Acopladas

| Tipo de Mudanca Realizada | Superficies Obrigatorias de Sincronizacao | Verificacao de Consistencia |
| :--- | :--- | :--- |
| **Novo modulo ou pacote em `src/vinyl_scraper/` ou `tests/`** | `docs/structure.md`, `tests/unit/` ou `tests/integration/` | Teto de **300 linhas**, AST clean (`make app-validate`) e **100% branch** (`make app-test`). |
| **Nova porta em `domain/ports.py` ou novo adaptador** | `docs/arquitetura.md`, `docs/structure.md`, `tests/` | Validacao AST e implementacao fiel do `typing.Protocol`. |
| **Alteracao em CLI, comandos ou fluxo de uso** | `README.md`, `docs/structure.md`, `tests/integration/` | Comandos e flags do `README.md` identicos aos entrypoints em `presentation/`. |
| **Alteracao em `.agents/` (agents, rules, skills, mcp.json)** | `docs/agent-coverage.md`, `AGENTS.md`, `docs/structure.md` | Matriz 100% rastreada em `docs/agent-coverage.md` sem links quebrados. |
| **Alteracao em `Makefile`, `clean_workspace.py`, `linters/` ou CI** | `docs/engineering-standards.md`, `docs/engineering-ci-release.md`, `README.md`, `AGENTS.md` | Paridade 1:1 confirmada entre `pre-commit`, `Makefile` e `.github/workflows/ci.yml`. |

---

## 5. Fontes Canonicas

- `AGENTS.md`
- `README.md`
- `docs/structure.md`
- `docs/arquitetura.md`
- `docs/engineering-standards.md`
- `docs/engineering-ci-release.md`
- `docs/agent-coverage.md`
- `Makefile`
- `scripts/operations/clean_workspace.py`