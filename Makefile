# ==============================================================================
#              AMAZON BR VINYL SCRAPER - CORE MATRIX MAKEFILE
# ==============================================================================

SHELL := /bin/bash
PRE_COMMIT_CONFIG=linters/pre-commit-config.yaml
ARGS ?= --input data/vinyls.json --output output/report.json

PYTHON := $(shell if [ -x .venv/bin/python ]; then echo .venv/bin/python; elif command -v python3 >/dev/null 2>&1; then command -v python3; else echo python; fi)

GREEN  := \033[1;32m
YELLOW := \033[1;33m
BLUE   := \033[1;34m
CYAN   := \033[1;36m
RESET  := \033[0m

.DEFAULT_GOAL := help

.PHONY: help app-install app-run app-lint app-validate app-security app-test app-build app-clean \
	app-pre-commit app-pre-commit-run app-setup \
	install run lint validate security test build clean pre-commit

help:
	@echo "  ci-quality               - Executa os gates técnicos do pre-commit e do CI"
	@echo "  ci-local                 - Executa todos os gates exigidos pelo CI"
	@echo "  clean-workspace          - Executa uma etapa, por exemplo AREA=python STAGE=test"
	@echo -e "$(BLUE)========================================================================$(RESET)"
	@echo -e "$(GREEN)             AMAZON BR VINYL SCRAPER - MENU DE AJUDA                   $(RESET)"
	@echo -e "$(BLUE)========================================================================$(RESET)"
	@echo -e "Uso: $(CYAN)make <comando>$(RESET)"
	@echo -e ""
	@echo -e "$(YELLOW)Python:$(RESET) $(PYTHON)"
	@echo -e ""
	@echo -e "$(YELLOW)App:$(RESET)"
	@echo -e "  $(GREEN)app-install$(RESET)          - Instala dependencias (requirements.txt + requirements-dev.txt + Playwright)"
	@echo -e "  $(GREEN)app-run$(RESET)              - Executa busca e analise (ARGS='--input data/vinyls.example.json')"
	@echo -e "  $(GREEN)app-setup$(RESET)            - Install + hook commit-msg (crash-first)"
	@echo -e "  $(GREEN)app-clean$(RESET)            - Limpa caches e artefatos locais"
	@echo -e ""
	@echo -e "$(YELLOW)Qualidade (SSOT Clean Workspace <-> Pre-commit <-> CI/CD):$(RESET)"
	@echo -e "  $(GREEN)app-lint$(RESET)             - Ruff check/format + Interrogate + Vulture + YAML/JSON"
	@echo -e "  $(GREEN)app-validate$(RESET)         - Mypy strict + AST camadas DDD + teto 300 linhas"
	@echo -e "  $(GREEN)app-security$(RESET)         - Bandit + pip-audit + Gitleaks"
	@echo -e "  $(GREEN)app-test$(RESET)             - Pytest + cobertura branch 100%"
	@echo -e "  $(GREEN)app-build$(RESET)            - Compileall de todo src/"
	@echo -e "  $(GREEN)app-pre-commit$(RESET)       - Instala hook commit-msg"
	@echo -e "  $(GREEN)app-pre-commit-run$(RESET)   - Roda hooks bidirecionais no stage commit-msg"
	@echo -e "$(BLUE)========================================================================$(RESET)"

app-install:
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -r requirements.txt -r requirements-dev.txt
	$(PYTHON) -m pip install -e . --no-deps
	$(PYTHON) -m playwright install chromium

app-run:
	$(PYTHON) -m vinyl_scraper.presentation.cli run $(ARGS)

app-pre-commit:
	chmod +x linters/git-hooks/bin/python linters/git-hooks/bin/resolve_venv_python.sh
	$(PYTHON) -m pre_commit install --hook-type pre-commit --hook-type commit-msg --config $(PRE_COMMIT_CONFIG)

app-pre-commit-run: ci-quality
	chmod +x linters/git-hooks/bin/python linters/git-hooks/bin/resolve_venv_python.sh
	@printf '%s\n' 'chore(repo): validacao local dos hooks' > .git/VINYL_COMMITLINT_MSG
	$(PYTHON) -m pre_commit run --all-files -c $(PRE_COMMIT_CONFIG) \
		--hook-stage commit-msg --commit-msg-filename .git/VINYL_COMMITLINT_MSG

app-setup: app-install app-pre-commit

install: app-install
run: app-run
lint: app-lint
validate: app-validate
security: app-security
test: app-test
build: app-build
clean: app-clean
pre-commit: app-pre-commit

CI_PYTHON ?= $(PYTHON)
CI_WORKSPACE = $(CI_PYTHON) scripts/operations/clean_workspace.py
QUALITY_PYPROJECT := pyproject.toml
QUALITY_PYTHON_PIN := .python-version
QUALITY_GATE_TARGETS := gate-python-lint gate-python-validate gate-python-security gate-python-test gate-python-build gate-workflows-lint
include linters/quality.mk

COMMITLINT = npx --yes -p @commitlint/cli -p @commitlint/config-conventional commitlint --config linters/commitlint.config.mjs

ci-commitlint:
	@set -eo pipefail; if [[ "$$COMMITLINT_PR_TITLE" == 1 ]]; then \
		IFS= read -r title; \
		message=$$(mktemp .commitlint-pr-XXXXXX); \
		trap 'rm -f -- "$$message"' EXIT; \
		printf '%s\n\n%s\n' "$$title" "Validação do assunto do pull request." > "$$message"; \
		$(COMMITLINT) --edit "$$message"; \
	elif [[ -n "$$COMMIT_BASE" ]]; then \
		$(COMMITLINT) --from "$$COMMIT_BASE" --to HEAD --verbose; \
	else \
		$(COMMITLINT) --last --verbose; \
	fi

ci-python: quality-parity
	+@set -e; for gate in gate-python-lint gate-python-validate gate-python-security gate-python-test gate-python-build; do \
		$(MAKE) --no-print-directory "$$gate"; \
	done

ci-workflows:
	+@set -e; for gate in gate-workflows-lint; do \
		$(MAKE) --no-print-directory "$$gate"; \
	done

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

gate-workflows-lint:
	pre-commit validate-config .pre-commit-config.yaml
	pre-commit validate-config linters/pre-commit-config.yaml
	yamllint -c .yamllint.yaml .github/ linters/pre-commit-config.yaml .pre-commit-config.yaml

.PHONY: ci-local ci-quality ci-commitlint ci-python ci-workflows $(QUALITY_GATE_TARGETS)
ci-local: ci-commitlint ci-python ci-workflows
ci-quality: ci-python ci-workflows
