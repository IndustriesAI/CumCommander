# Cum Commander - Production Makefile

.PHONY: help build start stop restart logs shell test clean deploy

# Default target
help:
	@echo "Cum Commander - Available Commands:"
	@echo ""
	@echo "Development:"
	@echo "  make build         Build Docker images"
	@echo "  make start         Start all services"
	@echo "  make stop          Stop all services"
	@echo "  make restart       Restart all services"
	@echo "  make logs          View logs from all services"
	@echo "  make shell         Open shell in web container"
	@echo ""
	@echo "Database:"
	@echo "  make db-shell      Open database shell"
	@echo "  make db-migrate    Run database migrations"
	@echo "  make db-init       Initialize database with default data"
	@echo "  make db-backup     Backup database"
	@echo "  make db-restore    Restore database from backup"
	@echo ""
	@echo "Maintenance:"
	@echo "  make test          Run tests"
	@echo "  make clean         Clean up containers and volumes"
	@echo "  make reset         Reset everything (WARNING: deletes data)"
	@echo ""
	@echo "Production:"
	@echo "  make deploy        Deploy to production"
	@echo "  make prod-logs     View production logs"
	@echo "  make prod-status   Check production status"

# Development commands
build:
	docker-compose build

start:
	docker-compose up -d

stop:
	docker-compose down

restart:
	docker-compose restart

logs:
	docker-compose logs -f

shell:
	docker-compose exec web /bin/bash

# Database commands
db-shell:
	docker-compose exec db psql -U cumcommander -d cumcommander

db-migrate:
	docker-compose exec web flask db upgrade

db-init:
	docker-compose exec web flask init-db

db-backup:
	@mkdir -p backups
	docker-compose exec db pg_dump -U cumcommander cumcommander > backups/backup-$(shell date +%Y%m%d_%H%M%S).sql

db-restore:
	@echo "Enter backup file path:"
	@read backup_file; docker-compose exec -T db psql -U cumcommander -d cumcommander < $$backup_file

# Testing and maintenance
test:
	docker-compose exec web python -m pytest tests/ -v

clean:
	docker-compose down -v --remove-orphans
	docker system prune -f

reset: clean
	@echo "WARNING: This will delete ALL data including the database!"
	@echo "Type 'yes' to continue:"
	@read confirm; if [ "$$confirm" = "yes" ]; then \
		docker-compose down -v; \
		docker volume rm $(shell docker volume ls -q | grep cumcommander) 2>/dev/null || true; \
		echo "Reset complete"; \
	else \
		echo "Reset cancelled"; \
	fi

# Production commands
deploy:
	@echo "Deploying to production..."
	docker-compose -f docker-compose.prod.yml build
	docker-compose -f docker-compose.prod.yml up -d
	@echo "Production deployment complete"

prod-logs:
	docker-compose -f docker-compose.prod.yml logs -f

prod-status:
	docker-compose -f docker-compose.prod.yml ps

# Celery management
celery-status:
	docker-compose exec worker-video celery -A app.tasks.celery inspect stats

celery-tasks:
	docker-compose exec worker-video celery -A app.tasks.celery inspect active

celery-purge:
	docker-compose exec worker-video celery -A app.tasks.celery purge

# Monitoring
stats:
	@echo "=== Container Status ==="
	docker-compose ps
	@echo ""
	@echo "=== Database Status ==="
	docker-compose exec web flask cli stats
	@echo ""
	@echo "=== Celery Workers ==="
	docker-compose exec worker-video celery -A app.tasks.celery inspect ping

# Security
update-deps:
	docker-compose exec web pip list --outdated

# Optimization
optimize:
	@echo "Optimizing containers..."
	docker image prune -f
	docker container prune -f
	docker volume prune -f

# Quick setup for new installations
setup: build db-init
	@echo "Setting up Cum Commander..."
	@echo "1. Creating database and default data..."
	make start
	sleep 10
	make db-init
	@echo "2. Setup complete!"
	@echo ""
	@echo "Access your application at:"
	@echo "  • Web: http://localhost:5000"
	@echo "  • Admin: http://localhost:5000/admin/dashboard"
	@echo "  • Default login: admin / admin123"