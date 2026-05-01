# Appendix

## Reproducibility Commands

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/08_run_full_pipeline.py
pytest
```

## Main Generated Files

- `data/processed/clean_monthly_data.csv`
- `results/model_outputs/model_results.csv`
- `results/model_outputs/model_results_robust.csv`
- `results/tables/model_comparison_adjusted_r2.csv`
- `results/tables/average_model_fit.csv`
- `results/tables/alpha_comparison.csv`
- `results/tables/factor_significance_summary.csv`
- `results/tables/model_improvement.csv`
- `results/figures/*.png`
- `paper/generated_results.md`
- `paper/results_values.json`
- `paper/paper_with_results.md`

