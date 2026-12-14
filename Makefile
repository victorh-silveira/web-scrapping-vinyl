# ==============================================================================
#              AMAZON BR VINYL SCRAPER - CORE MATRIX MAKEFILE
# ==============================================================================

SHELL := /bin/bash
PROJECT_TITLE := AMAZON BR VINYL SCRAPER
APP_DIR := .
PRE_COMMIT_CONFIG := .pre-commit-config.yaml
ARGS ?= --input data/vinyls.json --output output/report.json

PYTHON := $(shell if [ -x .venv/bin/python ]; then echo .venv/bin/python; elif command -v python3 >/dev/null 2>&1; then command -v python3; else echo python; fi)
CI_PYTHON ?= $(PYTHON)
CI_WORKSPACE = $(CI_PYTHON) scripts/operations/clean_workspace.py

QUALITY_PYPROJECT := pyproject.toml
QUALITY_PYTHON_PIN := .python-version
QUALITY_CLEAN_AREA := python
QUALITY_GATE_TARGETS := \
	gate-python-lint gate-python-validate gate-python-security gate-python-test gate-python-build \
	gate-scripts-lint gate-scripts-validate gate-scripts-security gate-scripts-test gate-scripts-build \
	gate-github-lint gate-github-validate gate-github-security gate-github-test gate-github-build

GREEN  := \033[1;32m
YELLOW := \033[1;33m
BLUE   := \033[1;34m
CYAN   := \033[1;36m
RED    := \033[1;31m
RESET  := \033[0m

.DEFAULT_GOAL := help

.PHONY: help app-install app-run app-lint app-validate app-security app-test app-build app-clean \
        app-setup app-pre-commit app-pre-commit-run \
        install run lint validate security test build clean pre-commit \
        ci-local ci-quality ci-commitlint ci-python ci-scripts ci-github ci-workflows $(QUALITY_GATE_TARGETS)

help:
	@printf '$(BLUE)========================================================================$(RESET)\n'
	@printf '$(GREEN)  $(PROJECT_TITLE) - MENU DE AJUDA$(RESET)\n'
	@printf '$(BLUE)========================================================================$(RESET)\n'
	@printf 'Uso: $(CYAN)make <comando>$(RESET)\n'
	@printf '\n$(YELLOW)App:$(RESET)\n'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'app-install' 'Instala dependencias (requirements + dev + Playwright)'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'app-run' 'Executa busca e analise (ARGS="--input ...")'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'app-setup' 'Instala dependencias e configura hooks Git'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'app-clean' 'Limpa caches e artefatos locais'
	@printf '\n$(YELLOW)Qualidade & CI/CD:$(RESET)\n'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'app-lint' 'Ruff check/format + Interrogate + Vulture + YAML/JSON'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'app-validate' 'Mypy strict + AST camadas DDD + teto 300 linhas'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'app-security' 'Bandit + pip-audit + Gitleaks'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'app-test' 'Pytest + cobertura branch 100%'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'app-build' 'Compileall de todo src/'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'app-pre-commit' 'Instala hooks pre-commit e commit-msg'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'app-pre-commit-run' 'Roda hooks bidirecionais no stage commit-msg'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'ci-quality' 'Executa os gates tecnicos do pre-commit e do CI'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'ci-local' 'Executa todos os gates exigidos pelo CI'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'clean-workspace' 'Executa uma etapa (ex: AREA=python STAGE=test)'
	@printf '$(BLUE)========================================================================$(RESET)\n'

# ------------------------------------------------------------------------------
# App & Hooks
# ------------------------------------------------------------------------------
app-install:
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -r requirements.txt -r requirements-dev.txt
	$(PYTHON) -m pip install -e . --no-deps
	$(PYTHON) -m playwright install chromium

app-run:
	$(PYTHON) -m vinyl_scraper.presentation.cli run $(ARGS)

app-setup: app-install app-pre-commit

app-pre-commit:
	chmod +x linters/git-hooks/bin/python linters/git-hooks/bin/resolve_venv_python.sh linters/git-hooks/install.sh
	bash linters/git-hooks/install.sh

app-pre-commit-run: ci-quality
	chmod +x linters/git-hooks/bin/python linters/git-hooks/bin/resolve_venv_python.sh
	@printf '%s\n' 'chore(repo): validacao local dos hooks' > .git/VINYL_COMMITLINT_MSG
	$(PYTHON) -m pre_commit run --all-files -c $(PRE_COMMIT_CONFIG) \
		--hook-stage commit-msg --commit-msg-filename .git/VINYL_COMMITLINT_MSG

# Aliases de Compatibilidade
install: app-install
run: app-run
lint: app-lint
validate: app-validate
security: app-security
test: app-test
build: app-build
clean: app-clean
pre-commit: app-pre-commit

# ------------------------------------------------------------------------------
# Quality Matrix & CI Gates
# ------------------------------------------------------------------------------
include linters/quality.mk

COMMITLINT = npx --yes -p @commitlint/cli -p @commitlint/config-conventional commitlint --config linters/commitlint.config.mjs

ci-commitlint:
	@set -eo pipefail; if [[ "$$COMMITLINT_PR_TITLE" == 1 ]]; then \
		IFS= read -r title; \
		message=$$(mktemp .commitlint-pr-XXXXXX); \
		trap 'rm -f -- "$$message"' EXIT; \
		printf '%s\n\n%s\n' "$$title" "Validação do assunto do pull request." > "$$message"; \
		$(COMMITLINT) --edit "$$message"; \
	elif [[ "$$COMMITLINT_STDIN" == 1 ]]; then \
		$(COMMITLINT) --verbose; \
	elif [[ -n "$$COMMIT_BASE" ]]; then \
		$(COMMITLINT) --from "$$COMMIT_BASE" --to HEAD --verbose; \
	else \
		$(COMMITLINT) --last --verbose; \
	fi

ci-python: quality-parity
	+@set -e; for gate in gate-python-lint gate-python-validate gate-python-security gate-python-test gate-python-build; do \
		$(MAKE) --no-print-directory "$$gate"; \
	done

ci-scripts:
	+@set -e; for gate in gate-scripts-lint gate-scripts-validate gate-scripts-security gate-scripts-test gate-scripts-build; do \
		$(MAKE) --no-print-directory "$$gate"; \
	done

ci-github:
	+@set -e; for gate in gate-github-lint gate-github-validate gate-github-security gate-github-test gate-github-build; do \
		$(MAKE) --no-print-directory "$$gate"; \
	done

ci-workflows: ci-github

gate-python-lint: quality-python-version
	$(CI_WORKSPACE) --area python --stage lint

gate-python-validate: quality-python-version
	$(CI_WORKSPACE) --area python --stage validate

gate-python-security: quality-python-version
	$(CI_WORKSPACE) --area python --stage security

gate-python-test: quality-python-version
	$(CI_WORKSPACE) --area python --stage test --coverage-fail-under 100

gate-python-build: quality-python-version
	$(CI_WORKSPACE) --area python --stage build

gate-scripts-lint:
	$(CI_WORKSPACE) --area scripts --stage lint

gate-scripts-validate:
	$(CI_WORKSPACE) --area scripts --stage validate

gate-scripts-security:
	$(CI_WORKSPACE) --area scripts --stage security

gate-scripts-test:
	$(CI_WORKSPACE) --area scripts --stage test

gate-scripts-build:
	$(CI_WORKSPACE) --area scripts --stage build

gate-github-lint:
	$(CI_WORKSPACE) --area github --stage lint

gate-github-validate:
	$(CI_WORKSPACE) --area github --stage validate

gate-github-security:
	$(CI_WORKSPACE) --area github --stage security

gate-github-test:
	$(CI_WORKSPACE) --area github --stage test

gate-github-build:
	$(CI_WORKSPACE) --area github --stage build

gate-workflows-lint: gate-github-lint

ci-local: ci-commitlint ci-python ci-github ci-scripts
ci-quality: ci-python ci-github ci-scripts
