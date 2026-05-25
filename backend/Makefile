# Makefile for Schess Backend

.PHONY: help install migrate createsuperuser run test clean docker-up docker-down

help:
	@echo "Schess Backend - Available Commands:"
	@echo "  make install          - Install dependencies"
	@echo "  make migrate          - Run database migrations"
	@echo "  make createsuperuser  - Create Django superuser"
	@echo "  make run              - Run development server"
	@echo "  make celery-worker    - Start Celery worker"
	@echo "  make celery-beat      - Start Celery beat"
	@echo "  make test             - Run tests"
	@echo "  make test-cov         - Run tests with coverage"
	@echo "  make lint             - Run linters"
	@echo "  make format           - Format code with black"
	@echo "  make clean            - Clean up cache files"
	@echo "  make docker-up        - Start Docker services"
	@echo "  make docker-down      - Stop Docker services"
	@echo "  make docker-logs      - View Docker logs"
	@echo "  make shell            - Open Django shell"

install:
	pip install -r requirements.txt

migrate:
	python manage.py migrate

createsuperuser:
	python manage.py createsuperuser

run:
	python manage.py runserver

celery-worker:
	celery -A config worker -l info

celery-beat:
	celery -A config beat -l info

test:
	pytest

test-cov:
	pytest --cov=apps --cov-report=html --cov-report=term-missing

lint:
	flake8 apps config
	isort --check-only apps config

format:
	black apps config
	isort apps config

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf htmlcov/
	rm -rf .coverage
	rm -rf .pytest_cache/

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f

docker-rebuild:
	docker-compose down
	docker-compose build --no-cache
	docker-compose up -d

shell:
	python manage.py shell

sample-data:
	python manage.py create_sample_data
