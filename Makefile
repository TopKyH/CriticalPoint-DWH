PYTHON ?= .venv/bin/python

.PHONY: setup simulate etl analyze pipeline dashboard test lint

setup:
	uv venv --python 3.11
	uv pip install --python $(PYTHON) -e '.[dev]'

simulate:
	$(PYTHON) -m criticalpoint.cli simulate

etl:
	$(PYTHON) -m criticalpoint.cli etl

analyze:
	$(PYTHON) -m criticalpoint.cli analyze

pipeline:
	$(PYTHON) -m criticalpoint.cli pipeline

dashboard:
	$(PYTHON) -m streamlit run app/dashboard.py

test:
	$(PYTHON) -m pytest

lint:
	$(PYTHON) -m ruff check .
