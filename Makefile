.PHONY: install run test lint format docker
install:
	pip install -r requirements-dev.txt
run:
	python -m uvicorn backend.main:app --reload --port 8000
test:
	pytest --cov=backend --cov-report=term-missing --cov-fail-under=80
lint:
	ruff check . && ruff format --check .
format:
	ruff check . --fix && ruff format .
docker:
	docker compose up --build
