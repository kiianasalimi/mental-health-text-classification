install:
	uv sync

environment:
	uv run python scripts/verify_environment.py

audit:
	uv run python scripts/audit_data.py

test:
	uv run pytest

coverage:
	uv run pytest --cov=src/mental_health_nlp

lint:
	uv run ruff check .

format-check:
	uv run ruff format --check .

type-check:
	uv run mypy src

quality:
	uv run ruff check .
	uv run ruff format --check .
	uv run mypy src
	uv run pytest

precommit:
	uv run pre-commit run --all-files
