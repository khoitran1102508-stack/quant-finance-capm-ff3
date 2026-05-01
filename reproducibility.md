# Reproducibility Guide

This guide explains how to reproduce the full empirical asset-pricing project from a clean checkout.

## Python Version

The project assumes Python 3.10 or newer. It uses standard scientific Python packages plus `statsmodels` for OLS estimation.

## Environment Setup

macOS or Linux:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/08_run_full_pipeline.py
pytest
```

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/08_run_full_pipeline.py
pytest
```

Windows Command Prompt:

```bat
python -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt
python scripts\08_run_full_pipeline.py
pytest
```

## Makefile Usage

```bash
make setup
make data
make clean-data
make validate
make models
make tables
make figures
make paper-results
make test
make all
```

## Pipeline Steps

1. `scripts/00_setup_project.py` creates required directories.
2. `scripts/01_download_data.py` downloads raw Kenneth French ZIP files into `data/raw/`.
3. `scripts/02_clean_data.py` parses monthly sections, converts percentages to decimals, and computes excess returns.
4. `scripts/03_validate_data.py` checks the cleaned dataset before modelling.
5. `scripts/04_run_models.py` estimates CAPM and FF3 for all 25 portfolios.
6. `scripts/05_make_tables.py` creates CSV and Markdown research tables.
7. `scripts/06_make_figures.py` creates PNG and PDF figures with matplotlib.
8. `scripts/07_generate_paper_results.py` writes generated numerical findings and `paper/paper_with_results.md`.

## Expected Output Files

- `data/processed/factors_monthly.csv`
- `data/processed/portfolio_returns_monthly.csv`
- `data/processed/clean_monthly_data.csv`
- `results/logs/download_log.txt`
- `results/logs/cleaning_summary.txt`
- `results/logs/validation_report.txt`
- `results/model_outputs/model_results.csv`
- `results/model_outputs/model_results_robust.csv`
- `results/model_outputs/model_summary.txt`
- `results/tables/*.csv`
- `results/tables/*.md`
- `results/figures/*.png`
- `results/figures/*.pdf`
- `paper/generated_results.md`
- `paper/results_values.json`
- `paper/paper_with_results.md`

## How to Verify Outputs

Run:

```bash
pytest
```

The tests check that cleaned data, model outputs, key tables, figures, and generated paper results exist and satisfy basic consistency checks.

## Rerunning From Scratch

To rerun the project from scratch, delete generated raw, processed, and results files if desired, then run:

```bash
python scripts/08_run_full_pipeline.py
pytest
```

Raw data are downloaded again from the Kenneth French Data Library. If the remote URLs are unavailable, the download script prints manual download instructions and stops without fabricating fallback results.

## Troubleshooting

- If `ModuleNotFoundError` appears, activate the virtual environment and rerun `pip install -r requirements.txt`.
- If downloads fail, check internet access and open `results/logs/download_log.txt` for the exact URL and error.
- If validation fails, read `results/logs/validation_report.txt` and `results/logs/cleaning_summary.txt`.
- If figures fail on a headless machine, confirm that `matplotlib` is installed. The project uses the non-interactive `Agg` backend.
- If tests fail because files are missing, rerun the full pipeline before running `pytest`.

