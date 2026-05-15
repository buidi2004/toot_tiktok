# Makefile for TikTok Automation Bot

.PHONY: help setup start stop restart logs clean test

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-20s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

setup: ## Initial setup - create directories and copy env file
	@echo "Setting up project..."
	@mkdir -p data/raw data/processed data/temp data/music
	@cp .env.docker .env
	@echo "Setup complete! Edit .env file with your configuration."

start: ## Start all services
	@echo "Starting services..."
	docker-compose up -d
	@echo "Services started!"
	@echo "PostgreSQL: localhost:5432"
	@echo "Redis: localhost:6379"
	@echo "RabbitMQ Management: http://localhost:15672"
	@echo "Prometheus: http://localhost:9090"
	@echo "Grafana: http://localhost:3000"
	@echo "Jaeger UI: http://localhost:16686"

stop: ## Stop all services
	@echo "Stopping services..."
	docker-compose down
	@echo "Services stopped!"

restart: ## Restart all services
	@echo "Restarting services..."
	docker-compose restart
	@echo "Services restarted!"

logs: ## Show logs from all services
	docker-compose logs -f

logs-api: ## Show API logs
	docker-compose logs -f api

logs-worker: ## Show worker logs
	docker-compose logs -f worker

logs-beat: ## Show scheduler (beat) logs
	docker-compose logs -f beat

logs-postgres: ## Show PostgreSQL logs
	docker-compose logs -f postgres

logs-redis: ## Show Redis logs
	docker-compose logs -f redis

logs-rabbitmq: ## Show RabbitMQ logs
	docker-compose logs -f rabbitmq

ps: ## Show running containers
	docker-compose ps

clean: ## Stop and remove all containers, volumes, and networks
	@echo "Cleaning up..."
	docker-compose down -v
	@echo "Cleanup complete!"

db-shell: ## Open PostgreSQL shell
	docker-compose exec postgres psql -U tiktokbot -d tiktokbot

redis-cli: ## Open Redis CLI
	docker-compose exec redis redis-cli

rabbitmq-shell: ## Open RabbitMQ shell
	docker-compose exec rabbitmq rabbitmqctl

test: ## Run tests
	@echo "Running tests..."
	pytest tests/ -v --cov=src --cov-report=html

test-unit: ## Run unit tests only
	pytest tests/unit/ -v

test-integration: ## Run integration tests only
	pytest tests/integration/ -v

lint: ## Run linters
	@echo "Running linters..."
	black src/ tests/
	isort src/ tests/
	flake8 src/ tests/
	mypy src/

format: ## Format code
	@echo "Formatting code..."
	black src/ tests/
	isort src/ tests/

install: ## Install Python dependencies
	pip install -r requirements.txt
	pip install -r requirements-dev.txt

install-dev: ## Install development dependencies
	pip install -r requirements-dev.txt

migrate: ## Run database migrations
	@echo "Running migrations..."
	# Add migration command here

backup-db: ## Backup PostgreSQL database
	@echo "Backing up database..."
	docker-compose exec -T postgres pg_dump -U tiktokbot tiktokbot > backup_$$(date +%Y%m%d_%H%M%S).sql
	@echo "Backup complete!"

restore-db: ## Restore PostgreSQL database (usage: make restore-db FILE=backup.sql)
	@echo "Restoring database from $(FILE)..."
	docker-compose exec -T postgres psql -U tiktokbot -d tiktokbot < $(FILE)
	@echo "Restore complete!"
