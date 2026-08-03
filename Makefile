.PHONY: backend-check backend-test backend-format-check backend-lint backend-typecheck frontend-lint frontend-typecheck frontend-test frontend-build verify

backend-format-check:
	cd backend && uv run ruff format --check .

backend-lint:
	cd backend && uv run ruff check .

backend-typecheck:
	cd backend && uv run mypy .

backend-check:
	cd backend && uv run python manage.py check

backend-test:
	cd backend && uv run pytest

frontend-lint:
	cd frontend && npm run lint

frontend-typecheck:
	cd frontend && npm run typecheck

frontend-test:
	cd frontend && npm run test

frontend-build:
	cd frontend && npm run build

verify: backend-format-check backend-lint backend-typecheck backend-check backend-test frontend-lint frontend-typecheck frontend-test frontend-build
