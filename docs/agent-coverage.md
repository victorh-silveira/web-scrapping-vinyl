# Matriz de Cobertura do Harness de IA — Amazon BR Vinyl Scraper

Documento canônico de rastreabilidade entre o ponto de entrada [`AGENTS.md`](../AGENTS.md), as regras permanentes, os subagentes especialistas, as habilidades operacionais, o manifesto MCP e os portões automatizados do repositório.

---

## 1. Visão Geral da Cobertura

O harness em [`.agents/`](../.agents/) é governado pelo manifesto [`AGENTS.md`](../AGENTS.md):

| Camada do Harness | Diretório / Arquivo | Quantidade | Papel Operacional |
| :--- | :--- | :---: | :--- |
| **Manifesto Central (SSOT)** | [`AGENTS.md`](../AGENTS.md) | 1 | Ponto de entrada único, invariantes globais, Hard Gates e roteamento por tarefa. |
| **Subagentes Especialistas** | [`.agents/agents/`](../.agents/agents/) | 10 | Núcleo sênior canônico (`arquiteto-de-software-senior`, `engenheiro-de-software-senior`, `python-senior`, `devops-senior`, `ci-cd-senior`, `qa-senior`, `testes-senior`). |
| **Regras Universais** | [`.agents/rules/`](../.agents/rules/) | 7 | Restrições normativas permanentes (`alwaysApply: true`) aplicadas em toda sessão. |
| **Habilidades Operacionais** | [`.agents/skills/`](../.agents/skills/) | 6 | Playbooks executáveis sob demanda (`vinyl-analyze-debug`, `vinyl-ci-release`, `vinyl-precommit`, `vinyl-repo-hygiene`, `vinyl-surface-sync`). |
| **Manifesto MCP** | [`.agents/mcp.json`](../.agents/mcp.json) | 1 | Configuração autocontida e offline (`{"mcpServers": {}}`), sem credenciais externas. |

---

## 2. Matriz Consolidada por Domínio Operacional

| Domínio / Área | Regra (`.agents/rules/`) | Skill (`.agents/skills/`) | Agente (`.agents/agents/`) | Documentação Canônica | Gate Verificador (`clean_workspace.py`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Arquitetura DDD & Clean** | [`vinyl-architecture-ddd.mdc`](../.agents/rules/vinyl-architecture-ddd.mdc) | [`vinyl-analyze-debug`](../.agents/skills/vinyl-analyze-debug/SKILL.md), [`vinyl-surface-sync`](../.agents/skills/vinyl-surface-sync/SKILL.md) | [`arquiteto-de-software-senior`](../.agents/agents/arquiteto-de-software-senior.md) | [`arquitetura.md`](arquitetura.md), [`structure.md`](structure.md) | `--stage validate` (análise AST) |
| **Pureza do Domínio & Finanças** | [`vinyl-domain-pure.mdc`](../.agents/rules/vinyl-domain-pure.mdc) | [`vinyl-analyze-debug`](../.agents/skills/vinyl-analyze-debug/SKILL.md) | [`arquiteto-de-software-senior`](../.agents/agents/arquiteto-de-software-senior.md) | [`arquitetura.md`](arquitetura.md) | `--stage validate` (`mypy --strict`) |
| **Engenharia Python 3.13 & 300 Linhas** | [`vinyl-engineering.mdc`](../.agents/rules/vinyl-engineering.mdc) | [`vinyl-precommit`](../.agents/skills/vinyl-precommit/SKILL.md), [`vinyl-repo-hygiene`](../.agents/skills/vinyl-repo-hygiene/SKILL.md), [`vinyl-surface-sync`](../.agents/skills/vinyl-surface-sync/SKILL.md) | [`arquiteto-de-software-senior`](../.agents/agents/arquiteto-de-software-senior.md) | [`engineering-standards.md`](engineering-standards.md), [`structure.md`](structure.md) | `--stage lint` (Ruff, `vulture`, 300 linhas) |
| **TDD & Cobertura Branch 100%** | [`vinyl-testing.mdc`](../.agents/rules/vinyl-testing.mdc) | [`vinyl-precommit`](../.agents/skills/vinyl-precommit/SKILL.md), [`vinyl-analyze-debug`](../.agents/skills/vinyl-analyze-debug/SKILL.md) | [`qa-senior`](../.agents/agents/qa-senior.md), [`testes-senior`](../.agents/agents/testes-senior.md) | [`engineering-standards.md`](engineering-standards.md) | `--stage test --coverage-fail-under 100` (`interrogate >= 100%`) |
| **CI/CD, Pre-commit & Release** | [`vinyl-ci-release.mdc`](../.agents/rules/vinyl-ci-release.mdc) | [`vinyl-ci-release`](../.agents/skills/vinyl-ci-release/SKILL.md), [`vinyl-precommit`](../.agents/skills/vinyl-precommit/SKILL.md) | [`devops-senior`](../.agents/agents/devops-senior.md), [`ci-cd-senior`](../.agents/agents/ci-cd-senior.md) | [`engineering-ci-release.md`](engineering-ci-release.md), [`CHANGELOG.md`](CHANGELOG.md) | `lint`, `validate`, `security`, `test`, `build` + `commitlint` |
| **Doutrina Ética & Anti-Bot** | [`vinyl-llm-doctrine.mdc`](../.agents/rules/vinyl-llm-doctrine.mdc) | [`vinyl-analyze-debug`](../.agents/skills/vinyl-analyze-debug/SKILL.md), [`vinyl-repo-hygiene`](../.agents/skills/vinyl-repo-hygiene/SKILL.md) | [`arquiteto-de-software-senior`](../.agents/agents/arquiteto-de-software-senior.md), [`devops-senior`](../.agents/agents/devops-senior.md), [`qa-senior`](../.agents/agents/qa-senior.md), [`testes-senior`](../.agents/agents/testes-senior.md) | [`arquitetura.md`](arquitetura.md), [`engineering-standards.md`](engineering-standards.md) | `--stage security` (`Bandit`, `pip-audit`, `Gitleaks`) + `--stage test` |

---

## 3. Rastreabilidade por Artefato Individual

### 3.1 Subagentes (`.agents/agents/`)

| Arquivo | Escopo Coberto | Regras e Skills Vinculadas |
| :--- | :--- | :--- |
| [`.agents/agents/arquiteto-de-software-senior.md`](../.agents/agents/arquiteto-de-software-senior.md) | Pureza de `domain/`, inversão via `typing.Protocol` (`domain/ports.py`), orquestração em `application/` e limite de 300 linhas. | `vinyl-architecture-ddd.mdc`, `vinyl-domain-pure.mdc`, `vinyl-engineering.mdc`, `vinyl-llm-doctrine.mdc`, `vinyl-analyze-debug`, `vinyl-surface-sync`. |
| [`.agents/agents/devops-senior.md`](../.agents/agents/devops-senior.md) | Paridade 1:1 entre `.pre-commit-config.yaml`, `Makefile`, `clean_workspace.py` e `.github/workflows/ci.yml`, além de `Bandit`, `pip-audit` e `Gitleaks`. | `vinyl-ci-release.mdc`, `vinyl-llm-doctrine.mdc`, `vinyl-ci-release`, `vinyl-precommit`, `vinyl-repo-hygiene`. |
| [`.agents/agents/qa-senior.md`](../.agents/agents/qa-senior.md), [`.agents/agents/testes-senior.md`](../.agents/agents/testes-senior.md) | Ciclo TDD (`Red -> Green -> Refactor`), fixtures determinísticas offline e cobertura de **100% de branches** no gate `test`. | `vinyl-testing.mdc`, `vinyl-llm-doctrine.mdc`, `vinyl-precommit`, `vinyl-analyze-debug`. |
| [`.agents/agents/ci-cd-senior.md`](../.agents/agents/ci-cd-senior.md) | Validação de mensagens com `linters/commitlint.config.mjs` e sincronização entre `linters/releaserc.json` e `docs/CHANGELOG.md`. | `vinyl-ci-release.mdc`, `vinyl-ci-release`, `vinyl-precommit`. |

### 3.2 Regras Universais (`.agents/rules/`)

| Arquivo | `alwaysApply` | Escopo Normativo |
| :--- | :---: | :--- |
| [`.agents/rules/vinyl-architecture-ddd.mdc`](../.agents/rules/vinyl-architecture-ddd.mdc) | `true` | Proíbe imports de `infrastructure/` ou `presentation/` em `domain/` e `application/`; exige contratos via `typing.Protocol` em `domain/ports.py`. |
| [`.agents/rules/vinyl-ci-release.mdc`](../.agents/rules/vinyl-ci-release.mdc) | `true` | Exige paridade 1:1 entre `pre-commit-config.yaml`, `Makefile`, `clean_workspace.py` e `ci.yml`, além de Conventional Commits em PT-BR. |
| [`.agents/rules/vinyl-domain-pure.mdc`](../.agents/rules/vinyl-domain-pure.mdc) | `true` | Restringe `domain/` à `stdlib` (`dataclasses`, `decimal`, `datetime`, `statistics`, `typing`) e exige `Money` com `Decimal` e `ROUND_HALF_UP`. |
| [`.agents/rules/vinyl-engineering.mdc`](../.agents/rules/vinyl-engineering.mdc) | `true` | Impõe `mypy --strict`, docstrings em PT-BR (`interrogate >= 100%`), teto de **300 linhas** por `.py`, `vulture` e proibição de `--no-verify`. |
| [`.agents/rules/vinyl-llm-doctrine.mdc`](../.agents/rules/vinyl-llm-doctrine.mdc) | `true` | Proíbe contorno de CAPTCHAs da Amazon BR; exige levantamento de `ScraperBlockedError` e preservação dos dados já coletados. |
| [`.agents/rules/vinyl-testing.mdc`](../.agents/rules/vinyl-testing.mdc) | `true` | Exige criação de testes unitários em `tests/unit/` antes da implementação e aprovação no gate `--coverage-fail-under 100`. |

### 3.3 Habilidades Especializadas (`.agents/skills/`) e MCP

| Arquivo | Gatilho Principal | Saídas e Verificações |
| :--- | :--- | :--- |
| [`.agents/skills/vinyl-analyze-debug/SKILL.md`](../.agents/skills/vinyl-analyze-debug/SKILL.md) | Falhas de parsing HTML na Amazon BR, filtro de edições ou cálculo de Black Friday / custo-benefício. | Fixtures offline em `tests/fixtures/` e recálculo local via `vinyl-scraper analyze --input ...`. |
| [`.agents/skills/vinyl-ci-release/SKILL.md`](../.agents/skills/vinyl-ci-release/SKILL.md) | Alterações em quality gates, hooks de pre-commit, workflows CI ou regras de release. | Paridade entre `pre-commit-config.yaml`, `Makefile`, `ci.yml`, `releaserc.json` e `docs/CHANGELOG.md`. |
| [`.agents/skills/vinyl-precommit/SKILL.md`](../.agents/skills/vinyl-precommit/SKILL.md) | Validação local pré-commit e diagnóstico de falhas nos estágios Python ou `commitlint`. | Execução sequencial de `lint`, `validate`, `security`, `test --coverage-fail-under 100` e `build`. |
| [`.agents/skills/vinyl-repo-hygiene/SKILL.md`](../.agents/skills/vinyl-repo-hygiene/SKILL.md) | Limpeza de caches temporários, auditoria de arquivos órfãos e segregação de runtime. | Execução de `clean_workspace.py --stage clean` e auditoria de `.env`, `*.db` e `output/`. |
| [`.agents/skills/vinyl-surface-sync/SKILL.md`](../.agents/skills/vinyl-surface-sync/SKILL.md) | Qualquer alteração estrutural na árvore de diretórios, CLI, Makefile ou harness `.agents/`. | Sincronização de `docs/structure.md`, `docs/agent-coverage.md`, `README.md` e `AGENTS.md`. |
| [`.agents/mcp.json`](../.agents/mcp.json) | Configuração de servidores MCP do projeto. | Mantido como `{"mcpServers": {}}` para preservar determinismo offline e zero exposição de segredos. |

## Perfis de engenharia

O [catálogo em AGENTS.md](../AGENTS.md#perfis-e-fluxo-de-trabalho) relaciona responsabilidades e stacks locais. A [regra comum](../.agents/rules/engenharia-senior.mdc) e a [skill de validação](../.agents/skills/validacao-por-camada/SKILL.md) orientam a verificação por camada.

O [CI/CD-Senior](../.agents/agents/ci-cd-senior.md) verifica a paridade entre `make ci-local` e os jobs obrigatórios do GitHub Actions.

## Execução do CI local

Para executar uma única etapa do runner, use `make clean-workspace AREA=python STAGE=test`. O Makefile resolve o caminho do script no projeto.

Na raiz do projeto, execute `make ci-local` em WSL/Linux. Cada job remoto chama o mesmo alvo de área disponível no Makefile. Para reproduzir apenas o job Python, execute `make ci-python`. A variável `CI_PYTHON` permite indicar o executável do ambiente. O verificador de paridade bloqueia divergências entre o conjunto local e as dependências da publicação.

Use um ambiente Python isolado com `requirements.txt`, `requirements-dev.txt` e o projeto instalado em modo editável. Os gates usam Gitleaks, pre-commit e Yamllint. A medição de branches e a cobertura de docstrings exigem 100%. Para verificar o intervalo de commits de um PR contra a referência local da branch principal, use `COMMIT_BASE=origin/main make ci-commitlint`.

Os alvos `app-lint`, `app-validate`, `app-security`, `app-test` e `app-build` chamam a mesma matriz de gates que os jobs do GitHub Actions. A matriz fica no `Makefile` e o contrato comum em `linters/quality.mk`. Uma etapa isolada pode ser executada com `make clean-workspace AREA=python STAGE=test`.

O hook de pre-commit executa `make ci-quality` em todo commit. O hook de commit-msg valida a mensagem. Use `make app-clean` para limpar o workspace explicitamente.

O CI valida os commits e o título do PR com a configuração de Commitlint do repositório. Editar o título dispara uma nova verificação. O título precisa atender às regras de assunto, tipo e escopo. O corpo continua sujeito às regras próprias dos commits.
