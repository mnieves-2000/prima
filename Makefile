.PHONY: help ci lint format typecheck test tf-check helm-check docker-check setup-act act

help: ## Show this help message
	@echo "Available targets:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-15s\033[0m %s\n", $$1, $$2}'

ci: lint typecheck test tf-check helm-check docker-check ## Run all CI checks locally on the host

lint: ## Run Ruff linter and formatting checks
	poetry run ruff check
	poetry run ruff format --check

format: ## Auto-format code using Ruff
	poetry run ruff check --fix
	poetry run ruff format

typecheck: ## Run mypy type checking
	poetry run mypy app tests

test: ## Run unit tests with coverage
	poetry run pytest tests/ --cov=app --cov-report=term-missing

tf-check: ## Initialize, format check, and validate Terraform
	terraform -chdir=infrastructure/terraform fmt -check
	terraform -chdir=infrastructure/terraform init -backend=false
	terraform -chdir=infrastructure/terraform validate

helm-check: ## Lint the Helm chart
	helm lint infrastructure/helm/user-service

docker-check: ## Build the Docker image locally
	docker build -t user-service:test .

setup-act: ## Install act via Homebrew if not installed
	@if ! command -v act >/dev/null 2>&1; then \
		echo "Installing act via Homebrew..."; \
		brew install act; \
	else \
		echo "act is already installed."; \
	fi

act: ## Run GitHub Actions locally using act (requires Docker)
	act -P ubuntu-latest=catthehacker/ubuntu:act-22.04

dev-compose: ## Run the development stack with Docker Compose (hot-reloaded)
	docker compose -f docker-compose.dev.yml up --build

dev-k8s: ## Watch files and continuously deploy changes to local Kubernetes cluster (Minikube/Kind)
	poetry run python scripts/local_watch_deploy.py
