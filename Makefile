.PHONY: install install-dev collect train evaluate api ui test lint ci clean docs-pdf

PYTHON ?= python3
export PYTHONPATH := src:$(PYTHONPATH)

install:
	$(PYTHON) -m pip install -e .

install-dev:
	$(PYTHON) -m pip install -e ".[dev]"

collect:
	$(PYTHON) -m goutte_deau.cli collect

train:
	$(PYTHON) -m goutte_deau.cli train

evaluate:
	$(PYTHON) -m goutte_deau.cli evaluate

api:
	uvicorn goutte_deau.api.main:app --host $${API_HOST:-127.0.0.1} --port $${API_PORT:-8000} --reload

ui:
	streamlit run ui/streamlit_app.py --server.headless true

test:
	pytest -q --cov=goutte_deau --cov-report=term-missing

lint:
	ruff check src tests ui
	ruff format --check src tests ui

ci: lint test

clean:
	rm -rf .pytest_cache .ruff_cache .coverage htmlcov
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

docs-pdf:
	@command -v pandoc >/dev/null 2>&1 && pandoc docs/rapport.md -o docs/exports/rapport.pdf --from markdown --pdf-engine=xelatex -V geometry:margin=2cm || \
	(command -v pandoc >/dev/null 2>&1 && pandoc docs/rapport.md -o docs/exports/rapport.pdf --from markdown || \
	echo "pandoc indisponible : le rapport Markdown reste la source de vérité.")
