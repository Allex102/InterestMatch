# Docker
up:
	docker compose up --build
down:
	docker compose down
up-prod:
	docker compose -f docker-compose.prod.yml up --build -d
logs:
	docker compose logs -f
docker-migrate:
	docker compose exec backend uv run alembic upgrade head
docker-makemigration:
	docker compose exec backend uv run alembic revision --autogenerate
docker-test:
	docker compose exec backend uv run pytest
docker-lint:
	docker compose exec backend uv run ruff check .
docker-format:
	docker compose exec backend uv run ruff format .
docker-shell:
	docker compose exec backend bash
db:
	docker compose exec postgres psql -U postgres

# CI/CD
deploy-staging:
	@echo "Deploying to staging..."
	ssh $(STAGING_HOST) "cd /opt/project-staging && docker compose up -d"
deploy-prod:
	@echo "Deploying to production..."
	ssh $(PROD_HOST) "cd /opt/project-prod && docker compose up -d"


# Backend
shell:
	docker compose exec backend bash

start:
	uv run uvicorn interest_match.src.main:app --reload


# Alembic
migrate:
	uv run alembic upgrade head
makemigration:
	uv run alembic revision --autogenerate -m "$(name)"


# Tests
test:
	uv run pytest -v -s


# Quality
check:
	uv run ruff check .
	uv run ruff format --check .
	uv run pytest -v -s

fix:
	uv run ruff check . --fix
	uv run ruff format .