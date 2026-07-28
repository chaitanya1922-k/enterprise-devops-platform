.PHONY: setup run test lint security compose-up compose-down docker-build
setup:
	python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
run:
	PORT=5001 .venv/bin/python -m app.main
test:
	.venv/bin/pytest -v
lint:
	.venv/bin/ruff check app tests
security:
	.venv/bin/bandit -r app -x tests
compose-up:
	docker compose up --build
compose-down:
	docker compose down
docker-build:
	docker build -t employee-portal:local .
