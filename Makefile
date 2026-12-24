.DEFAULT_GOAL := help
.PHONY: help check verify format install skill bump

help: ## Show this help
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  %-10s %s\n", $$1, $$2}'

install: ## Install the forge command, linked to this folder
	uv tool install --editable .

skill: ## Let Claude Code use forge when you start a new project
	mkdir -p ~/.claude/skills
	ln -sfn "$(CURDIR)/skills/new-project" ~/.claude/skills/new-project

format: ## Format and auto-fix
	uv run ruff format
	uv run ruff check --fix

check: ## Fast checks: lint, types and rendering of every variant
	uv run ruff format --check
	uv run ruff check
	uv run ty check
	uv run pytest

verify: ## Generate every variant and run its own checks and image build (needs Docker)
	uv run pytest -m e2e -n 3

bump: ## Raise the versions pinned in the template to recent releases
	uv run scripts/bump.py
