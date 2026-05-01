.PHONY: setup data clean-data validate models tables figures paper-results test all

PYTHON ?= python3

setup:
	$(PYTHON) scripts/00_setup_project.py

data:
	$(PYTHON) scripts/01_download_data.py

clean-data:
	$(PYTHON) scripts/02_clean_data.py

validate:
	$(PYTHON) scripts/03_validate_data.py

models:
	$(PYTHON) scripts/04_run_models.py

tables:
	$(PYTHON) scripts/05_make_tables.py

figures:
	$(PYTHON) scripts/06_make_figures.py

paper-results:
	$(PYTHON) scripts/07_generate_paper_results.py

test:
	pytest

all:
	$(PYTHON) scripts/08_run_full_pipeline.py
