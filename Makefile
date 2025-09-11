# MYCELIS Platform Development & Operations Makefile
# Optimized for both human developers and AI agents
# Follows 250-line architectural rule with modular targets

.PHONY: help up down restart status logs health db-migrate test lint build clean
.DEFAULT_GOAL := help

# Colors for output formatting
CYAN := \033[36m
GREEN := \033[32m
YELLOW := \033[33m
RED := \033[31m
BOLD := \033[1m
RESET := \033[0m

# Configuration variables
COMPOSE_FILE := docker-compose.yml
PROJECT_NAME := mycelis
BACKEND_DIR := backend
FRONTEND_DIR := frontend
POSTGRES_PASSWORD ?= mycelis_dev_password
SECRET_KEY ?= dev_secret_key_change_in_production

# Service definitions for targeted operations
CORE_SERVICES := postgres redis nats
APP_SERVICES := mycelis-command
DEV_SERVICES := adminer redis-commander
ALL_SERVICES := $(CORE_SERVICES) $(APP_SERVICES) $(DEV_SERVICES)

help: ## Show this help message
	@echo "$(BOLD)$(CYAN)MYCELIS Platform - Development & Operations$(RESET)"
	@echo "$(YELLOW)Available targets:$(RESET)"
	@awk 'BEGIN {FS = ":.*##"} /^[a-zA-Z_-]+:.*##/ { \
		printf "  $(CYAN)%-20s$(RESET) %s\n", $$1, $$2 \
	}' $(MAKEFILE_LIST)
	@echo "\n$(YELLOW)Service Management:$(RESET)"
	@echo "  $(CYAN)up-core$(RESET)              Start core infrastructure (postgres, redis, nats)"
	@echo "  $(CYAN)up-dev$(RESET)               Start with development tools"
	@echo "  $(CYAN)logs-[service]$(RESET)       View logs for specific service"
	@echo "\n$(YELLOW)Available services:$(RESET) $(ALL_SERVICES)"

# === CORE OPERATIONS ===
up: ## Start all services
	@echo "$(GREEN)Starting MYCELIS platform...$(RESET)"
	@POSTGRES_PASSWORD=$(POSTGRES_PASSWORD) SECRET_KEY=$(SECRET_KEY) \
		docker compose -f $(COMPOSE_FILE) up -d --build
	@$(MAKE) status

up-core: ## Start core infrastructure services only
	@echo "$(GREEN)Starting core infrastructure...$(RESET)"
	@POSTGRES_PASSWORD=$(POSTGRES_PASSWORD) \
		docker compose -f $(COMPOSE_FILE) up -d $(CORE_SERVICES)
	@$(MAKE) status

up-dev: ## Start all services with development tools
	@echo "$(GREEN)Starting development environment...$(RESET)"
	@POSTGRES_PASSWORD=$(POSTGRES_PASSWORD) SECRET_KEY=$(SECRET_KEY) \
		docker compose -f $(COMPOSE_FILE) --profile dev up -d --build
	@$(MAKE) status

down: ## Stop and remove all containers
	@echo "$(YELLOW)Stopping MYCELIS platform...$(RESET)"
	@docker compose -f $(COMPOSE_FILE) down
	@echo "$(GREEN)All services stopped$(RESET)"

restart: down up ## Restart all services

stop: ## Stop services without removing containers
	@echo "$(YELLOW)Stopping services...$(RESET)"
	@docker compose -f $(COMPOSE_FILE) stop
	@echo "$(GREEN)Services stopped$(RESET)"

start: ## Start previously created containers
	@echo "$(GREEN)Starting existing containers...$(RESET)"
	@docker compose -f $(COMPOSE_FILE) start
	@$(MAKE) status

# === SERVICE STATUS & MONITORING ===
status: ## Show service status
	@echo "$(BOLD)$(CYAN)Service Status:$(RESET)"
	@docker compose -f $(COMPOSE_FILE) ps --format table

health: ## Run comprehensive health check
	@echo "$(BOLD)$(CYAN)Running health checks...$(RESET)"
	@if command -v ./scripts/health-check.sh >/dev/null 2>&1; then \
		./scripts/health-check.sh; \
	else \
		echo "$(YELLOW)Health check script not found, using basic checks...$(RESET)"; \
		$(MAKE) health-basic; \
	fi

health-basic: ## Basic health check without script
	@echo "$(CYAN)Basic health status:$(RESET)"
	@for service in $(CORE_SERVICES) $(APP_SERVICES); do \
		echo -n "  $$service: "; \
		if docker compose -f $(COMPOSE_FILE) ps $$service | grep -q "Up"; then \
			echo "$(GREEN)✓ Running$(RESET)"; \
		else \
			echo "$(RED)✗ Stopped$(RESET)"; \
		fi; \
	done

# === LOGGING & DEBUGGING ===
logs: ## Show logs for all services
	@docker compose -f $(COMPOSE_FILE) logs -f --tail=100

logs-backend: logs-mycelis-command ## Alias for backend logs

logs-postgres logs-redis logs-nats logs-mycelis-command logs-adminer logs-redis-commander:
	@service_name=$(@:logs-%=%); \
	echo "$(CYAN)Showing logs for $$service_name...$(RESET)"; \
	docker compose -f $(COMPOSE_FILE) logs -f --tail=100 $$service_name

# === DATABASE OPERATIONS ===
db-shell: ## Access PostgreSQL shell
	@echo "$(CYAN)Connecting to PostgreSQL...$(RESET)"
	@docker compose -f $(COMPOSE_FILE) exec postgres psql -U mycelis -d mycelis

db-migrate: ## Run database migrations
	@echo "$(CYAN)Running database migrations...$(RESET)"
	@docker compose -f $(COMPOSE_FILE) exec mycelis-command \
		alembic upgrade head
	@echo "$(GREEN)Migrations completed$(RESET)"

db-migration: ## Create new migration (usage: make db-migration MESSAGE="description")
	@if [ -z "$(MESSAGE)" ]; then \
		echo "$(RED)Error: MESSAGE required. Usage: make db-migration MESSAGE='description'$(RESET)"; \
		exit 1; \
	fi
	@echo "$(CYAN)Creating migration: $(MESSAGE)$(RESET)"
	@docker compose -f $(COMPOSE_FILE) exec mycelis-command \
		alembic revision --autogenerate -m "$(MESSAGE)"

db-reset: ## Reset database (destructive!)
	@echo "$(RED)WARNING: This will destroy all data!$(RESET)"
	@read -p "Are you sure? (y/N) " -n 1 -r; echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		echo "$(YELLOW)Resetting database...$(RESET)"; \
		docker compose -f $(COMPOSE_FILE) down -v; \
		docker volume rm $(PROJECT_NAME)_postgres_data 2>/dev/null || true; \
		$(MAKE) up-core; \
		sleep 10; \
		$(MAKE) db-migrate; \
		echo "$(GREEN)Database reset complete$(RESET)"; \
	else \
		echo "$(GREEN)Operation cancelled$(RESET)"; \
	fi

# === DEVELOPMENT & TESTING ===
test: ## Run backend tests
	@echo "$(CYAN)Running backend tests...$(RESET)"
	@cd $(BACKEND_DIR) && \
		ENVIRONMENT=test SECRET_KEY=test_key POSTGRES_PASSWORD=test_pass \
		uv run pytest tests/ -v --cov=app --cov-report=term-missing

test-watch: ## Run tests in watch mode
	@echo "$(CYAN)Running tests in watch mode...$(RESET)"
	@cd $(BACKEND_DIR) && \
		ENVIRONMENT=test SECRET_KEY=test_key POSTGRES_PASSWORD=test_pass \
		uv run pytest tests/ -v --cov=app -f

lint-backend: ## Lint backend code
	@echo "$(CYAN)Linting backend code...$(RESET)"
	@cd $(BACKEND_DIR) && uv run black app tests && uv run isort app tests
	@echo "$(GREEN)Backend linting complete$(RESET)"

lint-frontend: ## Lint frontend code
	@echo "$(CYAN)Linting frontend code...$(RESET)"
	@cd $(FRONTEND_DIR) && npm run lint && npm run type-check
	@echo "$(GREEN)Frontend linting complete$(RESET)"

lint: lint-backend lint-frontend ## Lint all code

validate-frontend: ## Validate frontend build
	@echo "$(CYAN)Validating frontend...$(RESET)"
	@cd $(FRONTEND_DIR) && ./validate.sh

# === BUILD & DEPLOYMENT ===
build: ## Build all images
	@echo "$(CYAN)Building images...$(RESET)"
	@POSTGRES_PASSWORD=$(POSTGRES_PASSWORD) SECRET_KEY=$(SECRET_KEY) \
		docker compose -f $(COMPOSE_FILE) build --no-cache
	@echo "$(GREEN)Build complete$(RESET)"

build-backend: ## Build backend image only
	@echo "$(CYAN)Building backend image...$(RESET)"
	@docker compose -f $(COMPOSE_FILE) build mycelis-command

pull: ## Pull latest base images
	@echo "$(CYAN)Pulling latest images...$(RESET)"
	@docker compose -f $(COMPOSE_FILE) pull

# === CLEANUP OPERATIONS ===
clean: ## Remove containers and images
	@echo "$(YELLOW)Cleaning up containers and images...$(RESET)"
	@docker compose -f $(COMPOSE_FILE) down --rmi local -v --remove-orphans
	@docker system prune -f
	@echo "$(GREEN)Cleanup complete$(RESET)"

clean-volumes: ## Remove all volumes (destructive!)
	@echo "$(RED)WARNING: This will destroy all data!$(RESET)"
	@read -p "Are you sure? (y/N) " -n 1 -r; echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		echo "$(YELLOW)Removing volumes...$(RESET)"; \
		docker compose -f $(COMPOSE_FILE) down -v; \
		docker volume prune -f; \
		echo "$(GREEN)Volumes removed$(RESET)"; \
	else \
		echo "$(GREEN)Operation cancelled$(RESET)"; \
	fi

# === UTILITY OPERATIONS ===
shell-backend: ## Access backend container shell
	@docker compose -f $(COMPOSE_FILE) exec mycelis-command /bin/bash

api-docs: ## Open API documentation
	@echo "$(CYAN)API Documentation available at:$(RESET)"
	@echo "  http://localhost:9000/docs (Swagger UI)"
	@echo "  http://localhost:9000/redoc (ReDoc)"

env-check: ## Check environment configuration
	@echo "$(BOLD)$(CYAN)Environment Configuration:$(RESET)"
	@echo "  Project: $(PROJECT_NAME)"
	@echo "  Environment: $${ENVIRONMENT:-development}"
	@echo "  Postgres Password: $${POSTGRES_PASSWORD:-[using default]}"
	@echo "  Secret Key: $${SECRET_KEY:-[using default]}"
	@echo "  AI Mode: $${AI_MODE:-local}"
	@echo "  Air Gapped: $${AIR_GAPPED:-false}"

.PHONY: $(ALL_SERVICES:%=logs-%)