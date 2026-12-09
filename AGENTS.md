# AGENTS.md — Manifesto do Harness de IA do Amazon BR Vinyl Scraper

Ponto de entrada canônico e Single Source of Truth (SSOT) para agentes de inteligência artificial e desenvolvedores operando neste repositório.

---

## Perfis e fluxo de trabalho

O ambiente Python deste projeto usa **CPython 3.13.18**, fixado em [`.python-version`](.python-version).

Mantenha Money e as regras de preços no domínio, o histórico incremental em SQLite e a apresentação na CLI. Com uma fixture de CAPTCHA, confirme a interrupção da coleta e a preservação dos itens já persistidos.

- [CI/CD-Senior](.agents/agents/ci-cd-senior.md) — Execute `make ci-local` antes da entrega. As áreas obrigatórias são `ci-commitlint`, `ci-python`, `ci-workflows`.
- [DevOps-Senior](.agents/agents/devops-senior.md) — Coordena mudanças que cruzam build, CI e operação.
- [QA-Senior](.agents/agents/qa-senior.md) — Avalia critérios de aceite, riscos e prontidão da entrega.
- [Testes-Senior](.agents/agents/testes-senior.md) — Desenha e implementa testes de regressão por camada.
- [Observabilidade-Senior](.agents/agents/observabilidade-senior.md) — Avalia saúde, latência e falhas operacionais.
- [Logging-Senior](.agents/agents/logging-senior.md) — Revisa eventos de diagnóstico, correlação e redação de dados sensíveis.
- [Engenheiro de Software-Senior](.agents/agents/engenheiro-de-software-senior.md) — Implementa mudanças de comportamento preservando os contratos públicos.
- [Arquiteto de Software-Senior](.agents/agents/arquiteto-de-software-senior.md) — Revisa limites de domínio, portas e direção das dependências.
- [Python-Senior](.agents/agents/python-senior.md) — Revisa tipagem, recursos e compatibilidade do código Python.
- [DevOps-Senior · GitHub Actions](.agents/agents/devops-github-actions-senior.md) — Revisa mudanças operacionais em GitHub Actions.

Aplique a [regra de engenharia](.agents/rules/engenharia-senior.mdc) e a [skill de validação por camada](.agents/skills/validacao-por-camada/SKILL.md). Use o [prompt-modelo](prompt-model.md) para descrever a tarefa.


## 1. Idioma, Ambiente Operacional e Sobriedade

- **Ambiente de Execução**: Ambiente estritamente **WSL / Linux** com **Python 3.13.18**.
- **Idioma Obrigatório**: Respostas, documentações técnicas, docstrings Python, logs e mensagens de commit redigidos exclusivamente em **PT-BR**.
- **Sobriedade Visual**: Proibido o uso de emojis em código-fonte, docstrings, logs, mensagens de commit ou documentação técnica.
- **Autoexplicabilidade**: Docstrings obrigatórias em **PT-BR** em módulos, classes e métodos públicos (validadas por `interrogate >= 100%`).

---

## 2. Universo e Domínio da Aplicação

- **Domínio**: Coleta inteligente e análise estatística de preços de discos de vinil na **Amazon BR (`amazon.com.br`)**.
- **Fluxo Operacional**: Leitura de lista JSON -> Busca de todas as edições/versões de cada álbum -> Filtragem estrita de não-vinis -> Persistência incremental de histórico local (SQLite) + porta extensível externa -> Cálculo financeiro exato de média, mediana, comparativo Pré-Black Friday vs. Black Friday e score de custo-benefício -> Exportação JSON + tabela CLI Rich.
- **Arquitetura**: Domain-Driven Design (DDD), Clean Architecture (Ports & Adapters), princípios SOLID e Test-Driven Development (TDD).
- **Orquestração e Quality Gates**: Execução unificada via [`scripts/operations/clean_workspace.py`](scripts/operations/clean_workspace.py) e `Makefile` (`make help`, `app-lint`, `app-validate`, `app-security`, `app-test`, `app-build`, `app-clean`).

---

## 3. Doutrina do Agente e Fronteiras Éticas

- **O que o Agente É**: Copiloto generalista de engenharia de software sênior, arquitetura DDD/Clean, QA/TDD e automação CI/CD.
- **O que o Agente NÃO É**: Uma ferramenta para contornar proteções anti-bot. É estritamente proibido tentar resolver, simular, automatizar ou burlar CAPTCHAs ou desafios anti-bot da Amazon BR (`amazon.com.br`).
- **Protocolo Obrigatório de Bloqueio**: Ao detectar qualquer página de CAPTCHA ou bloqueio anti-bot, o coletor deve interromper imediatamente novas requisições, lançar `ScraperBlockedError` e preservar integralmente os registros válidos já coletados e persistidos até o momento da interrupção.

---

## 4. Arquitetura DDD, Clean Architecture e Pureza de Domínio

A direção de dependências aponta exclusivamente de fora para dentro (`presentation` / `infrastructure` -> `application` -> `domain`):

| Camada | Diretório Canônico | Responsabilidade Exclusiva | Restrições de Dependência |
| :--- | :--- | :--- | :--- |
| **Domain** | `src/vinyl_scraper/domain/` | Entidades de vinil, objetos de valor (`Money`), filtros de não-vinis, cálculos estatísticos (média, mediana, Pré-Black Friday vs. Black Friday, score de custo-benefício), exceções (`ScraperBlockedError`) e portas (`domain/ports.py`). | Utiliza apenas `stdlib` (`dataclasses`, `decimal`, `datetime`, `statistics`, `typing`). Zero imports de `application/`, `infrastructure/`, `presentation/` ou pacotes externos. |
| **Application** | `src/vinyl_scraper/application/` | Casos de uso, DTOs de aplicação e orquestração dos fluxos de coleta, persistência incremental e análise. | Depende apenas de `domain/` (incluindo `domain/ports.py`) e `stdlib`. Zero imports de `infrastructure/` ou `presentation/`. |
| **Infrastructure** | `src/vinyl_scraper/infrastructure/` | Implementações concretas dos protocolos de `domain/ports.py` (coletor/parser HTML da Amazon BR, repositório SQLite local, porta extensível externa). | Implementa contratos `typing.Protocol` definidos em `domain/ports.py`. |
| **Presentation** | `src/vinyl_scraper/presentation/` | Entrypoints CLI Rich (`vinyl-scraper`), exportação de relatórios JSON e **composition root exclusivo**. | Concentra a injeção de dependências concreta; zero regra de negócio estatística ou parsing HTML. |

---

## 5. Hard Gates Invioláveis

Nenhuma entrega, commit ou build pode ser aprovado se violar qualquer gate abaixo:

| Gate | Regra Estrita | Verificação / Ferramenta |
| :--- | :--- | :--- |
| **Fronteiras DDD/Clean (AST)** | Zero imports de `infrastructure/` ou `presentation/` dentro de `domain/` ou `application/`; adaptadores implementam `typing.Protocol` em `domain/ports.py`. | Análise AST (`make app-validate`) |
| **Pureza e Precisão Financeira** | `domain/` usa apenas `stdlib`; valores monetários usam `Money` com `Decimal` e `ROUND_HALF_UP` (proibido `float`). | Revisão estática + Mypy (`make app-validate`) |
| **Tipagem Estrita Python 3.13** | Anotações de tipo completas e estritas em todo `src/vinyl_scraper/`. | `mypy --strict` (`make app-validate`) |
| **Teto de Modularidade (300 Linhas)** | Nenhum arquivo `.py` em `src/vinyl_scraper/**/*.py` ultrapassa **300 linhas** de código. | Gate estrutural (`make app-lint`) |
| **Docstrings em PT-BR** | Docstrings obrigatórias em **PT-BR** em módulos, classes e métodos públicos com cobertura mínima de **100%**. | `interrogate >= 100%` (`make app-test`) |
| **Ausência de Código Morto** | Nenhum import, função, classe ou variável ociosa permanece no código-fonte. | `vulture` (`make app-lint`) |
| **TDD e Cobertura Branch 100%** | Novas regras de negócio nascem com testes unitários em `tests/unit/` antes da implementação; suite 100% offline. | `clean_workspace.py --stage test --coverage-fail-under 100` |
| **Segurança e Segredos (SecOps)** | Análise estática limpa, dependências sem CVEs críticos e zero vazamento de credenciais. | `Bandit`, `pip-audit` e `Gitleaks` (`make app-security`) |
| **Segregação de Runtime** | Proibido versionar ou adicionar ao staging `.env`, bancos `*.db`/`*.sqlite` ou relatórios em `output/`. | `.gitignore` + `Gitleaks` |
| **Fronteira Ética Anti-Bot** | Proibido contornar CAPTCHAs; bloqueios disparam `ScraperBlockedError` preservando dados já coletados. | Testes offline com fixtures HTML (`make app-test`) |
| **Commits e Integridade de Hooks** | Mensagens em Conventional Commits **PT-BR** (`linters/commitlint.config.mjs`); proibido `--no-verify` ou emojis. | `commitlint` + `pre-commit` |

---

## 6. Inventário Canônico do Harness (`.agents/`)

O diretório [`.agents/`](.agents/) padroniza subagentes, regras permanentes, habilidades e servidores MCP para qualquer ferramenta de IA, com matriz de rastreabilidade mantida em [`docs/agent-coverage.md`](docs/agent-coverage.md).

### 6.1 Subagentes Especialistas (`.agents/agents/`)

| Subagente | Arquivo Canônico | Escopo de Responsabilidade |
| :--- | :--- | :--- |
| **Arquiteto de Software Sênior** | [`.agents/agents/arquiteto-de-software-senior.md`](.agents/agents/arquiteto-de-software-senior.md) | Pureza de `domain/`, inversão de dependência via `typing.Protocol` (`domain/ports.py`), orquestração em `application/` e teto de 300 linhas. |
| **Engenheiro de Software & Python Sênior** | [`.agents/agents/engenheiro-de-software-senior.md`](.agents/agents/engenheiro-de-software-senior.md), [`.agents/agents/python-senior.md`](.agents/agents/python-senior.md) | Implementação limpa em Python 3.13, tipagem estrita e preservação dos contratos públicos. |
| **DevOps & CI/CD Sênior** | [`.agents/agents/devops-senior.md`](.agents/agents/devops-senior.md), [`.agents/agents/ci-cd-senior.md`](.agents/agents/ci-cd-senior.md), [`.agents/agents/devops-github-actions-senior.md`](.agents/agents/devops-github-actions-senior.md) | Paridade 1:1 entre `.pre-commit-config.yaml`, `Makefile`, `clean_workspace.py` e `.github/workflows/ci.yml`, além de `Bandit`, `pip-audit`, `Gitleaks` e Semantic Release. |
| **QA & Testes Sênior** | [`.agents/agents/qa-senior.md`](.agents/agents/qa-senior.md), [`.agents/agents/testes-senior.md`](.agents/agents/testes-senior.md) | Ciclo TDD (`Red -> Green -> Refactor`), fixtures determinísticas offline e **100% de cobertura de branches** no gate `test`. |

### 6.2 Regras Universais (`alwaysApply: true` em `.agents/rules/`)

| Regra | Arquivo Canônico | Diretriz Normativa |
| :--- | :--- | :--- |
| **Fronteiras DDD & Clean** | [`.agents/rules/vinyl-architecture-ddd.mdc`](.agents/rules/vinyl-architecture-ddd.mdc) | Isolamento estrito de `domain/` e `application/` e portas definidas via `typing.Protocol` em `domain/ports.py`. |
| **Bidirecionalidade CI/CD** | [`.agents/rules/vinyl-ci-release.mdc`](.agents/rules/vinyl-ci-release.mdc) | Paridade 1:1 entre `pre-commit`, `Makefile`, `clean_workspace.py` e `.github/workflows/ci.yml` + `commitlint` PT-BR. |
| **Pureza de Domínio e Finanças** | [`.agents/rules/vinyl-domain-pure.mdc`](.agents/rules/vinyl-domain-pure.mdc) | Uso exclusivo de `stdlib` em `domain/` e valores monetários encapsulados em `Money` (`Decimal` + `ROUND_HALF_UP`, nunca `float`). |
| **Engenharia Python 3.13** | [`.agents/rules/vinyl-engineering.mdc`](.agents/rules/vinyl-engineering.mdc) | `mypy --strict`, docstrings em **PT-BR** (`interrogate >= 100%`), teto de **300 linhas** por `.py`, `vulture` e proibição de `--no-verify`. |
| **Doutrina Ética Anti-Bot** | [`.agents/rules/vinyl-llm-doctrine.mdc`](.agents/rules/vinyl-llm-doctrine.mdc) | Proibição de contorno de CAPTCHAs da Amazon BR; levantamento imediato de `ScraperBlockedError` preservando dados já coletados. |
| **TDD e Cobertura 100%** | [`.agents/rules/vinyl-testing.mdc`](.agents/rules/vinyl-testing.mdc) | Testes unitários em `tests/unit/` antes da implementação e aprovação obrigatória em `--coverage-fail-under 100`. |

### 6.3 Habilidades Especializadas (`.agents/skills/`)

| Habilidade | Arquivo Canônico | Aplicação Operacional |
| :--- | :--- | :--- |
| **`vinyl-analyze-debug`** | [`.agents/skills/vinyl-analyze-debug/SKILL.md`](.agents/skills/vinyl-analyze-debug/SKILL.md) | Depuração offline de parsing HTML via fixtures em `tests/fixtures/`, classificação de edições e recálculo via `vinyl-scraper analyze --input ...`. |
| **`vinyl-ci-release`** | [`.agents/skills/vinyl-ci-release/SKILL.md`](.agents/skills/vinyl-ci-release/SKILL.md) | Manutenção da paridade bidirecional entre `pre-commit`, `Makefile` e `.github/workflows/ci.yml`, além de `linters/releaserc.json` e `docs/CHANGELOG.md`. |
| **`vinyl-precommit`** | [`.agents/skills/vinyl-precommit/SKILL.md`](.agents/skills/vinyl-precommit/SKILL.md) | Execução sequencial dos 5 estágios via `clean_workspace.py` (`lint`, `validate`, `security`, `test --coverage-fail-under 100`, `build`) e `commitlint`. |
| **`vinyl-repo-hygiene`** | [`.agents/skills/vinyl-repo-hygiene/SKILL.md`](.agents/skills/vinyl-repo-hygiene/SKILL.md) | Remoção determinística de caches locais via `clean_workspace.py --stage clean` e auditoria de arquivos órfãos e runtime. |
| **`vinyl-surface-sync`** | [`.agents/skills/vinyl-surface-sync/SKILL.md`](.agents/skills/vinyl-surface-sync/SKILL.md) | Sincronização obrigatória entre código, testes, `Makefile`, `docs/structure.md`, `docs/agent-coverage.md` e `README.md` após mudanças estruturais. |

### 6.4 Manifesto MCP (`.agents/mcp.json`)

- Arquivo canônico: [`.agents/mcp.json`](.agents/mcp.json) (`{"mcpServers": {}}`), mantendo o harness 100% autocontido e offline no ambiente WSL Linux, sem exposição de credenciais externas.

---

## 7. Comandos Canônicos e Bidirecionalidade CI/CD

Tanto os hooks locais (`linters/pre-commit-config.yaml`) quanto o `Makefile` e o pipeline remoto (`.github/workflows/ci.yml`) delegam a execução ao orquestrador [`scripts/operations/clean_workspace.py`](scripts/operations/clean_workspace.py):

| Alvo `Makefile` | Comando Direto (`clean_workspace.py`) | Escopo Verificado |
| :--- | :--- | :--- |
| `make app-lint` | `python scripts/operations/clean_workspace.py --area python --stage lint` | Formatação, estilo, `vulture` e teto de **300 linhas**. |
| `make app-validate` | `python scripts/operations/clean_workspace.py --area python --stage validate` | `mypy --strict` e validação AST de fronteiras DDD/Clean. |
| `make app-security` | `python scripts/operations/clean_workspace.py --area python --stage security` | `Bandit`, `pip-audit` e `Gitleaks`. |
| `make app-test` | `python scripts/operations/clean_workspace.py --area python --stage test --coverage-fail-under 100` | `pytest` 100% offline com **100% branch** e `interrogate >= 100%`. |
| `make app-build` | `python scripts/operations/clean_workspace.py --area python --stage build` | Empacotamento e integridade estrutural do build. |
| `make app-clean` | `python scripts/operations/clean_workspace.py --area python --stage clean` | Remoção de caches e artefatos temporários locais. |

---

## 8. Convenção de Commits (Conventional Commits PT-BR)

Governada por [`linters/commitlint.config.mjs`](linters/commitlint.config.mjs) e sincronizada com [`linters/releaserc.json`](linters/releaserc.json) e [`docs/CHANGELOG.md`](docs/CHANGELOG.md):

- **Formato Obrigatório**: `tipo(escopo): assunto descritivo em PT-BR` (iniciado por verbo de ação em português; proibido verbos em inglês no assunto e proibido emojis).
- **Tipos Permitidos**: `build`, `chore`, `ci`, `docs`, `feat`, `fix`, `perf`, `qa`, `refactor`, `revert`, `style`, `test`
- **Escopos Permitidos**: `all`, `app`, `cli`, `config`, `deps`, `domain`, `infra`, `linters`, `parser`, `repo`, `scraper`, `test`
- **Exemplos Conformes**:
  - `feat(scraper): adicionar extração de edições importadas na Amazon BR`
  - `fix(parser): corrigir normalização de preço promocional na Black Friday`
  - `docs(repo): consolidar manifesto AGENTS.md com inventário completo do harness`

---

## 9. Matriz de Roteamento e Leitura por Tarefa

| Tipo de Tarefa | Leitura Inicial Obrigatória | Subagente / Skill Recomendada |
| :--- | :--- | :--- |
| Qualquer alteração estrutural no repositório | este arquivo + [`docs/agent-coverage.md`](docs/agent-coverage.md) + [`docs/structure.md`](docs/structure.md) | `vinyl-surface-sync` |
| Arquitetura DDD, Clean, `domain/ports.py` ou `Money` | [`docs/arquitetura.md`](docs/arquitetura.md) + [`docs/structure.md`](docs/structure.md) | `arquiteto-de-software-senior` / `vinyl-analyze-debug` |
| Depuração de parsing HTML, filtros ou cálculo Black Friday | [`tests/fixtures/`](tests/fixtures/) + [`docs/arquitetura.md`](docs/arquitetura.md) | `vinyl-analyze-debug` / `testes-senior` |
| Testes unitários/integração offline e cobertura 100% | [`docs/engineering-standards.md`](docs/engineering-standards.md) + `tests/unit/` | `qa-senior` / `vinyl-precommit` |
| Qualidade estática, AST, SecOps e pre-commit local | [`docs/engineering-standards.md`](docs/engineering-standards.md) + [`linters/pre-commit-config.yaml`](linters/pre-commit-config.yaml) | `devops-senior` / `vinyl-precommit` |
| CI/CD bidirecional, Commitlint e Semantic Release | [`docs/engineering-ci-release.md`](docs/engineering-ci-release.md) + [`linters/releaserc.json`](linters/releaserc.json) | `ci-cd-senior` / `vinyl-ci-release` |
| Higienização de caches e auditoria de runtime | [`scripts/operations/clean_workspace.py`](scripts/operations/clean_workspace.py) | `vinyl-repo-hygiene` |

---

## 10. Protocolo de Fechamento (Definition of Done)

Antes de considerar qualquer tarefa concluída no **Amazon BR Vinyl Scraper**:

1. Garanta que toda nova regra de negócio possui testes unitários em `tests/unit/` escritos antes da implementação (TDD) e executa 100% offline.
2. Execute todos os portões obrigatórios:
   ```bash
   make app-lint
   make app-validate
   make app-security
   make app-test
   make app-build
   pre-commit run --config linters/pre-commit-config.yaml --all-files
   make app-clean
